"""Audit the released archive and regenerate results from the individual runs.

Only the standard library is needed. Use repeat.py for a solver replay.
"""
import argparse
from ast import literal_eval
import sys
from hashlib import sha256
import json
from pathlib import Path
from statistics import fmean, median
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paired_report
import direct_report
import fit_report
from audit import (BASE, DEFAULT, PANEL, close, count, decode, input_check, line_check,
                   need, read, required, validate)

ENVELOPE = "channel-envelope"
CHORD = "channel-chord"
MATRIX = "channel-matrix"


def contents():
    root = BASE.parent
    return {str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest()
            for folder in (BASE, DEFAULT) for p in sorted(folder.rglob("*"))
            if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store"}


def controls():
    channel = read(DEFAULT/"check_channel.json")
    need(len(channel["dense"]) == 180 and max(channel["order"]["stable"]) > 1e-4,
         "Symmetric rule or order-sensitive control")
    for trial in channel["dense"]:
        need(abs(trial["t"]-trial["reference"]) < 2e-10 and
             trial["gap"] <= trial["epsilon"]+2e-10 and
             (not trial["active"] or trial["overshoot"] > trial["epsilon"]), "Threshold")
    pair = read(DEFAULT/"controls-initial.json")
    need(pair["separating_input"]["projected_error"] < 1e-10 and
         pair["separating_input"]["projected_difference"] > .01 and
         pair["dense"]["minimum_under_smaller_share"] > .125, "Pair controls")
    stress = read(DEFAULT/"conditioning.json")
    need(all(row["guarded"]["error"] < 1e-7 for row in stress["stress"]) and
         max(row["original"]["error"] for row in stress["stress"]) > .5,
         "Ill-conditioned Gram control")
    zero = stress["plateau"]
    need(zero["max_abs"] < .1 and zero["objective_change"] < 0 and
         len(zero["records"]) == 9 and
         all(t["nonzero"] == 0 and t["digest_match"] for t in zero["records"].values()),
         "Zero-code plateau or scaled control")
    for name in ("check_envelope.json", "repair/check_envelope.json"):
        tests = read(DEFAULT/name)
        eps = tests["epsilon"]
        need(eps == .125 and len(tests["cases"]) == 256 and len(tests["knapsack"]) == 64,
             "Envelope coverage")
        for row in tests["cases"]:
            need(row["observed"] <= row["arbitrary_worst"]+1e-10 and
                 max(row["attainment_error"], row["orthogonal_error"]) < 1e-10 and
                 row["packing_max"] <= 1+1e-10 and row["selected_gap"] <= eps+1e-10 and
                 fmean(row["contrast"])+1e-12 >= row["chord"], "Bound or attainment")
        for row in tests["knapsack"]:
            c, z, y = (row[k] for k in ("squared_norm","packing","dual_slack"))
            p, cap = row["dual_price"], row["limit"]
            need(len(c) == len(z) == len(y) and min(z+y+[p]) >= 0 and max(z) <= cap+1e-12 and
                 sum(a*b for a,b in zip(c,z)) <= 1+1e-12 and
                 all(a*p+b >= 1-1e-12 for a,b in zip(c,y)) and
                 close(sum(z),row["primal"]) and close(p+cap*sum(y),row["dual"]) and
                 close(row["primal"],row["dual"]) and row["gap"] <= eps+1e-10, "Packing dual")
        c = tests["controls"]
        need(close(c["unsafe"],1/6) and c["guarded"] < eps and
             c["identical_gap_no_sharing"] < 1e-10 and max(c["identical_contrast"]) < .9,
             "Negative controls")
    tie = c["tie"]
    spreads = {k:max(max(v)-min(v) for v in zip(*rows)) for k,rows in tie.items()}
    need(spreads["strict"] > .1 and spreads["guarded"] < 1e-13, "Tie regression")
    return dict(max_selected_gap=max(t["selected_gap"] for t in tests["cases"]),
                max_witness_error=max(t["attainment_error"] for t in tests["cases"]),
                permutation_spread=spreads)


def same_trace(before, after):
    for field in ("spec","trajectory","norms","group_stats"):
        need(before[field] == after[field], "Changed "+field)
    for k, v in before["summary"].items():
        if k not in ("cpu_s","wall_s","peak_process_rss"):
            need(after["summary"][k] == v, "Changed "+k)


def interrupted(data):
    lines = (DEFAULT/"interrupted/many100.txt").read_text().splitlines()
    prefix = "size-many-scalar-100 reference_pgm "
    need(lines[-1] == "size-many-scalar-100 pgm started" and lines[-2].startswith(prefix),
         "Interrupted reference")
    result = literal_eval(lines[-2][len(prefix):])
    renewed = data["size-many-scalar-100"]["records"]["reference_pgm"]["summary"]
    need(without_timing(result) == without_timing(renewed), "Recovered size trial differs")
    for name, keys in [("envelopes/channels-6102",{"cns","reference_cns"}),
                       ("panels/p-1739-3-3-decorrelate-scalar",{"pgm","cns"})]:
        folder = DEFAULT/"interrupted"/name.split("/")[1]
        old = read(folder/"records.json.gz")
        need(old["records"].keys() == keys and old["data"] == data[name]["data"],
             "Lost interrupted result")
        with ZipFile(folder/"dictionaries.npz") as a, ZipFile(DEFAULT/name/"dictionaries.npz") as b:
            for key in keys | {"initial"}:
                need(a.read(key+".npy") == b.read(key+".npy"), "Restart dictionary differs")
        for key in keys:
            same_trace(old["records"][key], data[name]["records"][key])


def same_inputs(saved, fresh):
    need(saved["data"] == fresh["data"], "Replay inputs differ")
    need(saved["software"]["sources"] == fresh["software"].get("sources"),
         "Replay solver sources differ")
    need(saved.get("reordered_sha256") == fresh.get("reordered_sha256"),
         "Reordered input digest differs")
    for field in ("exchange_axis","exchanged_sha256"):
        need(saved.get(field) == fresh.get(field), "Exchanged input differs")


def prefix(early, longer):
    same_inputs(early, longer)
    for label in ("reference_pgm", "pgm"):
        row, target = early["records"][label], longer["records"][label]
        n = row["spec"]["iterations"]
        need(n < target["spec"]["iterations"] and row["spec"] == dict(target["spec"], iterations=n),
             "Different scale settings")
        for k in ("trajectory", "norms"):
            need(row[k] == target[k][:n], "Changed earlier " + k)


def scale(data):
    """Check both independent runs at every earlier checkpoint, not just the last scalar."""
    result = {}
    for size in ("single", "many", "wide"):
        for layout in ("vector", "scalar"):
            start = f"size-{size}-{layout}-"
            counts = (500,) if size == "wide" else (3, 100, 250)
            later = data[start+str(counts[-1])]
            for n in counts[:-1]:
                prefix(data[start+str(n)], later)
            cells = {}
            for n in counts:
                row = data[start+str(n)]
                ref, test = [row["records"][key]["summary"] for key in ("reference_pgm","pgm")]
                need(all(ref[k] == test[k] for k in ("dictionary_sha256","coefficient_sha256")),
                     "Different scale endpoint")
                need(max(row["comparisons"]["pgm"].values()) == 0, "Changed scale comparison")
                cells[n] = dict(initial=test["initial"], last=test["last"], ratio=test["ratio"],
                                span=test["span"], reduced=test["ratio"] < .6,
                                settled=n >= 50 and test["span"] <= .005,
                                cpu_s=[ref["cpu_s"],test["cpu_s"]], wall_s=[ref["wall_s"],test["wall_s"]],
                                rss=[ref["peak_process_rss"],test["peak_process_rss"]])
            result[start[:-1]] = cells
    return result


def check_rejections(data):
    """Reject one-field changes in memory without altering the archive."""
    name = "envelopes/cyclic-6102"
    saved = data[name]
    args = next(case for case in required() if case[0] == name)
    shape = input_check(saved, args)
    row = saved["records"][ENVELOPE]
    with ZipFile(DEFAULT/name/"dictionaries.npz") as z:
        dictionary = decode(z, ENVELOPE, shape, row["summary"]["dictionary_sha256"])

    def check_row(changed):
        line_check(name, ENVELOPE, changed, dictionary, shape, 250, 2, 3, False)

    check_row(row)
    same_inputs(saved, saved)
    layout = dict(row["spec"]["layout"], groups="singleton")
    bad_group = dict(row, spec=dict(row["spec"], layout=layout))
    stats = row["group_stats"]
    bad_active = dict(row, group_stats=[dict(stats[0], active=0, share=.1)]+stats[1:])
    swap = data["pairs/exchange-vector-3209"]
    bins = paired_report.load_bins(DEFAULT/"bins.jsonl")
    sample = bins[-1]
    probes = sample["probes"]
    def corrupted(**change):
        entry = dict(sample,probes=[dict(probes[0],**change)]+probes[1:])
        paired_report.inspect_bins(bins[:-1]+[entry],data)
    fits=fit_report.probes(DEFAULT,data)
    signed=fits[0]["probes"]
    def changed_fit(**change):
        entry=dict(fits[0],probes=[dict(signed[0],**change)]+signed[1:])
        fit_report.inspect([entry]+fits[1:],data)
    short = data["size-single-vector-100"]
    long = data["size-single-vector-250"]
    def changed_prefix(engine, field):
        row = long["records"][engine]
        change = dict(row, **{field: list(reversed(row[field]))})
        prefix(short, dict(long, records=dict(long["records"], **{engine: change})))
    checks = [
        lambda: changed_prefix("pgm", "trajectory"),
        lambda: changed_prefix("reference_pgm", "norms"),
        lambda: prefix(short, data["size-many-scalar-250"]),
        lambda: fit_report.inspect(fits[:-1],data),
        lambda: changed_fit(group=[0,1,2]),
        lambda: changed_fit(max_gap=.126),
        lambda: changed_fit(max_width=.000011),
        lambda: changed_fit(conjugacy_error=.1),
        lambda: changed_fit(element_error=.3),
        lambda: changed_fit(identity=0),
        lambda: same_inputs(swap, dict(swap, exchanged_sha256="0"*64)),
        lambda: paired_report.inspect_bins(bins[:-1],data),
        lambda: corrupted(bins=543),
        lambda: corrupted(group=[1,0]),
        lambda: corrupted(weight_error=.03),
        lambda: corrupted(max_gap=.13),
        lambda: corrupted(symmetric=.3),
        lambda: same_inputs(saved, dict(saved, reordered_sha256="0"*64)),
        lambda: same_inputs(saved, dict(saved, software=dict(saved["software"], sources={}))),
        lambda: input_check(dict(saved, data=dict(saved["data"], channel_test="copy")), args),
        lambda: check_row(bad_group),
        lambda: check_row(bad_active),
        lambda: check_row(dict(row, summary=dict(row["summary"], last=.1))),
    ]
    for check in checks:
        try:
            check()
        except ValueError:
            continue
        raise ValueError("Invalid replay accepted")
    return len(checks)


def without_timing(value):
    if isinstance(value, dict):
        return {k:without_timing(v) for k,v in value.items()
                if k not in {"cpu_s","wall_s","mean_cpu_s","mean_wall_s","peak_process_rss","column_cpu_s",
                             "retrain_cpu_s","verify_cpu_s"}}
    if isinstance(value, list):
        return [without_timing(v) for v in value]
    return value


def compare_replay(folder, data):
    """Compare all newly generated runs on a matching numerical stack."""
    cases = [case for case in required(repair=False)
             if (folder/case[0]/"records.json.gz").is_file()]
    controls_found = []
    for name in ("controls-initial.json","check_channel.json","check_envelope.json","conditioning.json","check_pair.json"):
        if (folder/name).is_file():
            baseline = DEFAULT/"repair" if name == "check_envelope.json" else DEFAULT
            need(without_timing(read(baseline/name)) == without_timing(read(folder/name)),
                 "Replay control differs "+name)
            controls_found.append(name)
    if (folder/"bins.jsonl").is_file():
        rows = paired_report.load_bins(folder/"bins.jsonl")
        paired_report.inspect_bins(rows,data)
        need(without_timing(rows) == without_timing(paired_report.load_bins(DEFAULT/"bins.jsonl")),
             "Replay bin probes differ")
        controls_found.append("bins.jsonl")
    if (folder/"fit/probes.jsonl").exists():
        measured=fit_report.probes(folder,data)
        need(without_timing(measured)==without_timing(fit_report.probes(DEFAULT,data)),
             "Directed training probes changed")
        controls_found.append("fit/probes.jsonl")
    if (folder/"directed").exists():
        before,after = DEFAULT/"directed",folder/"directed"
        direct_report.summarize(after,data)
        for name in ("data.json","results/check.json","check_directed.json.gz"):
            need(without_timing(read(before/name)) == without_timing(read(after/name)), "Different "+name)
        for name in ("grams.npz","results/witness.npz"):
            with ZipFile(before/name) as a, ZipFile(after/name) as b:
                need(sorted(a.namelist()) == sorted(b.namelist()) and
                     all(a.read(k) == b.read(k) for k in a.namelist()), "Different "+name)
        def measurements(src):
            lines = (src/"results/design.jsonl").read_bytes().splitlines()
            return without_timing([json.loads(line) for line in lines])
        need(measurements(before) == measurements(after), "Different directed optimum")
        if (after/"coefficients.npz").exists():
            direct_report.sources(after)
            controls_found.append("directed/coefficients.npz")
        controls_found.append("directed")
    need(cases or controls_found, "No solver runs or controls to compare")
    for name, fresh in validate(folder,cases).items():
        saved = data[name]
        same_inputs(saved,fresh)
        for key, row in saved["records"].items():
            same_trace(row, fresh["records"][key])
        if "held_out" in saved:
            need(without_timing(saved["held_out"]) == without_timing(fresh["held_out"]),
                 "Holdout differs")
    return dict(runs=len(cases),controls=controls_found)


def allocation(data):
    out = {}
    for seed in (345,2217,6102):
        label = f"channels-{seed}"
        origin = data["envelopes/"+label]
        refs = data["groups/"+label] if seed != 6102 else origin
        repaired = data["repair/"+label]
        need(refs["data"] == origin["data"] == repaired["data"], "Unmatched inputs")
        initial = set()
        for stage in ("groups","envelopes","repair") if seed != 6102 else ("envelopes","repair"):
            with ZipFile(DEFAULT/stage/label/"dictionaries.npz") as z:
                initial.add(z.read("initial.npy"))
        need(len(initial) == 1, "Different starting dictionaries")
        rows = {method: refs["records"][method] for method in ("cns",CHORD,MATRIX)}
        rows[ENVELOPE] = repaired["records"][ENVELOPE]
        raw = origin["records"][ENVELOPE]
        same_trace(raw, rows[ENVELOPE])
        stats = rows[ENVELOPE]["group_stats"]
        share = fmean(v["share"] for v in stats)
        chord = fmean(v["same_codes_chord"] for v in stats)
        need(0 < share < chord, "Allocation comparison")
        out[seed] = dict(share=share, same_codes_chord=chord, reduction=1-share/chord, points=100*(chord-share),
                         active=fmean(v["active"] for v in stats),
                         losses={k:v["summary"]["last"] for k,v in rows.items()},
                         cpu_s={k:v["summary"]["cpu_s"] for k,v in rows.items()},
                         original_cpu_s=raw["summary"]["cpu_s"])
    original = data["envelopes/cyclic-6102"]
    fixed = data["repair/cyclic-6102"]
    same_trace(original["records"][ENVELOPE], fixed["records"][ENVELOPE])
    need(original["reordered_sha256"] == fixed["reordered_sha256"], "Different cycle")
    return out


def panels(data):
    runs = [r for k,r in data.items() if k.startswith("panels/")]
    need(len(runs) == 48, "Missing sensitivity panels")
    panel = {}
    for stage in ("train","test"):
        values = []
        for r in runs:
            if stage == "train":
                values.append({k:v["summary"]["last"] for k,v in r["records"].items()})
            else:
                values.append({k:v["last"] for k,v in r["held_out"]["runs"].items()})
        panel[stage] = {}
        for method in PANEL:
            if method == "stable":
                continue
            delta = [row["stable"]/row[method]-1 for row in values]
            panel[stage][method] = dict(wins=sum(d < -.001 for d in delta),
                                        ties=sum(abs(d) <= .001 for d in delta),
                                        losses=sum(d > .001 for d in delta),
                                        median_change=median(delta))
    stable = [r["records"]["stable"] for r in runs]
    shifted = [r["data"]["mean_correlation"] for r in runs if r["data"]["channel_test"] == "decorrelate"]
    panel["shifted_correlation"] = [min(shifted),max(shifted)]
    panel["mean_active"] = fmean(v["active"] for r in stable for v in r["group_stats"])
    panel["by_method"] = {}
    for k in PANEL:
        train = [r["records"][k] for r in runs]
        test = [r["held_out"]["runs"][k] for r in runs]
        panel["by_method"][k] = dict(
            median_train_cpu_s=median(row["summary"]["cpu_s"] for row in train),
            median_test_cpu_s=median(row["cpu_s"] for row in test),
            median_test_gap=median(row["relative_gap"] for row in test),
            max_test_gap=max(row["relative_gap"] for row in test),
            flat=[r["run"] for r in runs if len({v[0] for v in r["records"][k]["trajectory"]}) == 1])
    return panel


def report(data):
    interrupted(data)
    reference = [max(d.values()) for key,r in data.items() if "/cyclic-" not in key
                 for d in r["comparisons"].values()]
    need(max(reference) <= .001, "Reference deviation")
    cyclic = [max(d.values()) for key,r in data.items() if "/cyclic-" in key
              for k,d in r["comparisons"].items() if k != "stable"]
    need(max(cyclic) < 1e-10, "Whole-channel cycle")
    return dict(archive=count(data), controls=controls(), invalid_cases_rejected=check_rejections(data),
                scale=scale(data), two_row=paired_report.checks(data),
                source_blocks=direct_report.sources(DEFAULT/"directed"),
                directed=direct_report.summarize(DEFAULT/"directed",data),
                directed_training=fit_report.report(DEFAULT,data,same_trace),
                max_reference_error=max(reference),
                max_cycle_error=max(cyclic), allocation=allocation(data), panels=panels(data))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--details", action="store_true", help="Print every training endpoint")
    cli.add_argument("--replay", type=Path, help="Also compare a replay logs directory exactly")
    args = cli.parse_args()
    need(contents() == read(BASE.parent/"sha256.json"), "Source or evidence inventory differs")
    data = validate(DEFAULT,required())
    results = report(data)
    if args.replay:
        results["exact_replays"] = compare_replay(args.replay, data)
    print(json.dumps(results, indent=2, allow_nan=False))
    if args.details:
        for key, run in data.items():
            for name, r in run["records"].items():
                print(key,name,json.dumps(dict(first=r["trajectory"][0][0],**r["summary"])))
