"""Regrade complete, ordered and exact sets. Measurement files are never scoring keys."""
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path
from statistics import median
import gzip
import json
import math
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import trial
from grade import dump, ensure
from outcomes import assess, changes, prefer, summarize

DEVELOPMENT = ("previous", "diagnostics", "comparisons", "settings", "revision", "lexical")


def observations(folder, fresh, timing_file="timings.json"):
    expected = (trial.FRESH,) if fresh else trial.DEVELOPMENT
    packets = json.loads(gzip.decompress((folder / "packets.json.gz").read_bytes()))
    times = json.loads((folder / timing_file).read_bytes())
    ensure(set(packets) == set(times["preparation"]) == set(expected), "Missing bank")
    ensure(set(times["readers"]) == set(trial.ALL) and len(set(times["readers"].values())) == 6,
           "Missing or repeated engine")
    planned = []
    for label in expected:
        ensure(set(packets[label]) == set(trial.HOLDOUT if fresh else trial.ALL), "Missing treatment")
        repetitions = 4 if fresh else 2
        for rep in range(repetitions):
            planned.extend((label, name, rep) for name in trial.order(label, rep))
        planned.append((label, "checkout", repetitions))
    fields = ("label", "name", "rep")
    ensure([tuple(t[k] for k in fields) for t in times["trials"]] == planned, "Incomplete or swapped sequence")
    for entry in [times["startup"], *times["preparation"].values()]:
        ensure(all(entry[field] > 0 and math.isfinite(entry[field]) for field in ("cpu", "wall")), "Setup clock")
    for t in times["trials"]:
        name = "revision" if t["name"] == "checkout" else t["name"]
        leads = packets[t["label"]][name]
        ensure(t["elapsed_s"] > 0 and math.isfinite(t["elapsed_s"]), "Process measurement")
        for row, lead in zip(t["logs"], leads, strict=True):
            ensure(all(type(row[k]) is int and row[k] >= 0 for k in ("wall_ns", "cpu_ns", "packet_bytes")),
                   "Invalid timing or size")
            # Comparison strips the absolute path before counting bytes. The public packet
            # then replaces <store>/<id>/state.json and the random request identifiers.
            original = []
            for item in lead:
                record = dict(item, record=f"<store>/{item['record']}/state.json")
                if "request_id" in record:
                    record["request_id"] = "0" * 32 + "-" + str(item["attempt"])
                original.append(record)
            ensure(row["packet_bytes"] == len(dump(original).encode()), "Inconsistent delivered bytes")
    return packets, times


def measured(times, label, name):
    blocks = [b for b in times["trials"] if b["label"] == label and b["name"] == name]
    sizes = {tuple(r["packet_bytes"] for r in b["logs"]) for b in blocks}
    ensure(len(sizes) == 1, "Invalid or inconsistent packet lengths")
    def milliseconds(field):
        return median(sum(r[field] for r in b["logs"]) / 1e6 for b in blocks)
    return sum(next(iter(sizes))), milliseconds("cpu_ns"), milliseconds("wall_ns"), median(
        b["elapsed_s"] for b in blocks)


def table(out, fields, rows):
    out.extend(["| " + " | ".join(fields) + " |", "| " + " | ".join(["---"] * len(fields)) + " |"])
    for row in rows:
        ensure(len(row) == len(fields), "Ragged table")
        out.append("| " + " | ".join(str(x).replace("|", "∣") for x in row) + " |")
    out.append("")


def paired(old, new, outcome):
    w, l = changes(old, new, outcome)
    return f"{len(w)} / {len(old) - len(w) - len(l)} / {len(l)}"


def extra(grades, metric):
    if metric == "positive":
        return [r for r in grades if r["targets"]], "complete"
    if metric == "empty":
        return [r for r in grades if not r["targets"]], "exact"
    return grades, metric


def all_pairs(results):
    for rival, method in combinations(results, 2):
        stats = []
        for field in ("exact", "positive", "empty"):
            prior, name = extra(results[rival], field)
            later, _ = extra(results[method], field)
            stats.append(paired(prior, later, name))
        yield [method, rival, *stats]

def subsets(questions, results):
    domains = sorted({q["domain"] for q in questions})
    all_rows = results["previous"], results["revision"]
    for omit in (False, True):
        for subject in domains:
            indices = [i for i, q in enumerate(questions) if (q["domain"] == subject) != omit]
            old, new = [[data[i] for i in indices] for data in all_rows]
            def cells(data):
                s = summarize([questions[i] for i in indices], data)
                return f"{s['exact']} / {s['complete']} / {s['abstained']} / {s['unsafe']}"
            yield [("Without " if omit else "") + subject, len(indices),
                   cells(old), cells(new), paired(old, new, "exact")]


def result_table(out, label, bank, packets, times, key, fresh):
    names = trial.HOLDOUT if fresh else DEVELOPMENT
    qs = bank["questions"]
    rated = {k: assess(bank, packets[k], key) for k in names}
    prior = summarize(qs, rated["previous"])
    positives, missing = prior["positive"], prior["negative"]
    out.extend([f"{len(qs)} questions. {positives} positive, {missing} requiring abstention, "
                f"{prior['targets']} requested references. {prior['note_sets']} note groups.", ""])
    rows = []
    counts = {}
    measurements = {}
    for name, grades in rated.items():
        s = counts[name] = summarize(qs, grades)
        rows.append([name, s["exact"], s["clean_positive"], s["complete"], s["first"], s["abstained"],
                     s["references"], s["delivered"], s["matched"], s["unsafe"]])
    table(out, ["Reader", "Exact", "Exact positive", "All references", "First", "Empty", "Found",
                "Delivered", "Note groups", "Unsafe"], rows)
    costs = []
    for name in names:
        exact = counts[name]["exact"]
        size, cpu, wall, elapsed = measured(times, label, name)
        measurements[name] = size
        costs.append([name, f"{size:,}", f"{cpu:.1f}", f"{wall:.1f}", f"{elapsed:.3f}",
                      f"{cpu / exact:.2f}" if exact else "—", f"{size / exact:,.1f}" if exact else "—"])
    table(out, ["Reader", "Bytes", "CPU ms", "Wall ms", "Process s", "CPU ms / exact", "Bytes / exact"], costs)
    table(out, ["Reader", "Against", "Exact", "Complete positive", "Correctly empty"], all_pairs(rated))
    table(out, ["Subject", "Questions", "Previous", "Revision", "Exact pairs"], subsets(qs, rated))
    def ids(matches):
        return ", ".join(f"`{r['id']}`" for r in matches) or "none"

    losses = changes(rated["previous"], rated["revision"])[1]
    out.extend([f"Exact sets lost to the previous reader — {ids(r for r in rated['previous'] if r['id'] in losses)}.",
                f"Incomplete positive sets — {ids(r for r in rated['revision'] if r['targets'] and not r['complete'])}.",
                f"False returns — {ids(r for r in rated['revision'] if not r['targets'] and not r['exact'])}.", ""])
    flags = [[name, r["id"], ", ".join(r["flags"])] for name, rr in rated.items() for r in rr if r["flags"]]
    if flags:
        table(out, ["Reader", "Question", "Record errors"], flags)
    return prefer(prior, counts["revision"], measurements["previous"], measurements["revision"])


def render(folder, fresh=False, repeat=None):
    packets, times = observations(folder, fresh)
    if repeat:
        candidate, again = observations(repeat, fresh)
        ensure(dump(candidate) == dump(packets) and again["readers"] == times["readers"], "Unstable repeat")
    labels = (trial.FRESH,) if fresh else trial.DEVELOPMENT
    title = "Transfer to the fifth evidence bank" if fresh else "Development on exposed banks"
    output = ["# " + title, "",
              "Exact includes the empty cases. The next three scores concern positive questions. "
              "All references counts questions where the packet contained every required record. "
              "Found and delivered count individual records. A note group must be complete on all related questions. "
              "Empty counts correct abstentions. Unsafe counts disclosures or unsupported records.", "",
              "Each timing column is a median of totals over complete lookup blocks. Process time includes startup. "
              "Bytes use the normalized root and full request identifiers. Every lookup contributes cost. "
              "A dash means no finite observed cost per exact packet. Times exclude model inference.", "",
              "Pairs give wins / ties / losses for the first named method against the second. "
              "Subject rows give exact / complete positive / correctly empty / unsafe. "
              "Their pairs compare the revision with the previous method.", ""]
    decisions = []
    for label in labels:
        bank = trial.build.read(trial.SUITE / label / (
            "catalogue.json" if label == "confirmation" else "cases/catalogue.json"))
        evidence = packets[label]
        prior = trial.historical(label)
        if prior is not None:
            ensure(dump(evidence["previous"]) == dump(prior), "Changed starting reader")
        output.extend(["## " + label.capitalize(), ""])
        keys = {"Author": None}
        if fresh:
            predictions = trial.build.read(trial.SUITE / label / "review/predictions.json")
            keys["Independent reader"] = predictions
            disagreements = sum(set(predictions[q["id"]]["targets"]) != set(q["targets"])
                                for q in bank["questions"])
            output.extend([f"{disagreements} differences in the two sets of target labels.", ""])
        for who, key in keys.items():
            if fresh:
                output.extend(["### " + who, ""])
            decisions.append(result_table(output, label, bank, evidence, times, key, fresh))
    if fresh:
        verdict = "met" if all(decisions) else "did not meet"
        output.extend([f"The revision {verdict} the registered selection rule across the two keys.", ""])
    output.extend(["## Additional costs", "",
                   "Startup includes extraction of the pinned readers. Preparation includes version checks, creation "
                   "and verification of the evidence ledgers. Checkout times cover a separate parity pass.", ""])
    setup = [(name, f"{t['cpu']:.3f}", f"{t['wall']:.3f}")
             for name, t in {"Startup": times["startup"], **times["preparation"]}.items()]
    table(output, ["Preparation", "Child CPU s", "Elapsed s"], setup)
    table(output, ["Checkout", "Bytes", "Lookup CPU ms", "Process s"],
          [[label, size, f"{cpu:.2f}", f"{seconds:.3f}"] for label in labels
           for size, cpu, _, seconds in [measured(times, label, "checkout")]])
    if not fresh:
        _, second = observations(folder, fresh, "second-timings.json")
        ensure(second["readers"] == times["readers"], "Changed reader in the second build")
        output.extend(["## Cost of rebuilding and repeating the development experiment", "",
                       "The second build gave identical packets. Preparation includes child process CPU. "
                       "Lookups include all six readers, both orders and the additional checkout pass. "
                       "Elapsed times sum the subprocess intervals within a replay. These records omit "
                       "untimed scripting and the exploratory searches.", ""])
        rows = []
        for name, data in (("First", times), ("Second", second)):
            phases = [data["startup"], *data["preparation"].values()]
            cpu = sum(p["cpu"] for p in phases)
            wall = sum(p["wall"] for p in phases)
            seconds = sum(b["elapsed_s"] for b in data["trials"])
            work = sum(r["cpu_ns"] for b in data["trials"] for r in b["logs"]) / 1e9
            rows.append([name, f"{cpu:.3f}", f"{wall:.3f}", f"{work:.3f}", f"{seconds:.3f}"])
        table(output, ["Build", "Setup CPU s", "Setup wall s", "Lookup CPU s", "Process wall s"], rows)
    return "\n".join(output)


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--fresh", action="store_true")
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--repeat", type=Path)
    args = cli.parse_args()
    root = trial.SUITE / trial.FRESH if args.fresh else HERE
    body = render(root / "measurements", args.fresh, args.repeat)
    if args.check:
        ensure(body == (root / "results.md").read_text(), "Changed report")
        print("Record sets, costs, comparisons and report agree.")
    else:
        print(body, end="")
