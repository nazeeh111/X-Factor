"""Check the two-row allocations, exchanged runs and actual frequency probes."""
import json
import math
from itertools import product
from statistics import fmean
from zipfile import ZipFile

from audit import DEFAULT, close, decode, delta, need, read, reject, unique

STEPS = (1, 10, 50, 100, 250)
PAIR = ("scalar-3209", "scalar-8263", "vector-3209", "vector-8263")
CHANNELS = ("channels-345", "channels-2217", "channels-6102")


def cost(row):
    need(all(math.isfinite(row[k]) and row[k] > 0 for k in ("cpu_s", "wall_s")), "Missing probe cost")


def synthetic(control):
    cost(control)
    need(control["seed"] == 42195 and control["epsilon"] == .125, "Two-row parameters")
    rows = control["rows"]
    grid = list(product((1, 2, 5, 8), (.25, 2.2), range(15)))
    need([(r["m"],r["sigma"],r["sample"]) for r in rows] == grid, "Two-row coverage")
    for row in rows:
        t, u, back = (row[k] for k in ("proposal", "oracle", "reversed"))
        need(len(t) == len(u) == len(back) == 2 and
             all(0 <= x <= 1 for x in t + u + back), "Contrast range")
        error = max(abs(a-b) for a,b in zip(t,u))
        need(close(error, row["projected_error"]) and error < 2e-8 and
             all(abs(a-b) < 1e-10 for a,b in zip(t,back)), "Numerical projection or exchange")
        need(-1e-9 < row["gap"] < .125+1e-9 and
             0 <= row["symmetric"] <= min(t)+1e-9, "Symmetric control or inverse")
        need(row["probes"] == 256 and type(row["feasible"]) is int and
             0 <= row["feasible"] <= 256, "Perturbation counts")
        if row["sample"] in (0, 2):
            need(min(t) >= 1-1e-10, "Equal rows or zero")
    strict = sum(sum(r["proposal"]) > 2*r["symmetric"]+.01 for r in rows)
    need(strict > 0, "No strict reduction")
    return dict(systems=len(rows), strict=strict, trials=sum(r["probes"] for r in rows),
                feasible=sum(r["feasible"] for r in rows), max_gap=max(r["gap"] for r in rows),
                max_projection_error=max(r["projected_error"] for r in rows),
                cpu_s=control["cpu_s"], wall_s=control["wall_s"])


def load_bins(file):
    return [json.loads(line, parse_constant=reject, object_pairs_hook=unique)
            for line in file.read_bytes().splitlines()]


def inspect_bins(rows, data):
    expected = [("envelopes/"+name,"channel-envelope") for name in CHANNELS]
    expected += [("pairs/"+name,"minimal") for name in PAIR]
    need([(r["run"],r["method"]) for r in rows] == expected, "Missing or duplicate bin replay")
    all_bins = []
    for r in rows:
        cost(r)
        run = data[r["run"]]["records"][r["method"]]
        for key in ("coefficient_sha256", "dictionary_sha256"):
            need(r[key] == run["summary"][key], "Probe endpoint")
        channel = r["method"] == "channel-envelope"
        if channel:
            groups = ([0,2,4], [1,3,5])
        elif "/scalar-" in r["run"]:
            groups = ([0,2], [1,3])
        else:
            groups = ([0,1],)
        probes = r["probes"]
        need([(p["step"],p["group"]) for p in probes] == list(product(STEPS,groups)),
             "Probe step or grouping differs")
        for p in probes:
            need(p["bins"] == 544 and all(type(p[k]) is int and 0 <= p[k] <= 544
                 for k in ("on_boundary","zero")) and p["on_boundary"]+p["zero"] <= 544,
                 "Bin coverage")
            need(-1e-9 < p["min_gap"] <= p["max_gap"] < .125+1e-9 and
                 all(0 <= p[k] < 1e-9 for k in ("augmented_gram_error","conjugacy_error")) and
                 0 <= p["chord"] <= 1-1/len(p["group"]), "Inverse or residual conservation")
            if not channel:
                need(0 <= p["weight_error"] < 1e-10 and
                     0 <= p["share"] <= p["symmetric"]+1e-10 <= .5+2e-10,
                     "Actual row allocation")
        shifts = []
        fields = (("chord","same_codes_chord"),) if channel else (
            ("share","share"), ("symmetric","same_codes_symmetric"))
        for step, (measured, target) in product(STEPS, fields):
            x = fmean(p[measured] for p in probes if p["step"] == step)
            shifts.append(abs(x-run["group_stats"][step-1][target]))
        need(max(shifts) < 1e-10 and close(r["chord_error"], max(shifts) if channel else 0)
             and close(r["mass_error"], 0 if channel else max(shifts)), "Same-coefficient comparison")
        all_bins.extend(probes)
    return dict(systems=len(all_bins), bins=sum(p["bins"] for p in all_bins),
                zero=sum(p["zero"] for p in all_bins), boundary=sum(p["on_boundary"] for p in all_bins),
                **{k:max(p.get(k,0) for p in all_bins) for k in
                   ("max_gap","augmented_gram_error","conjugacy_error","weight_error")},
                max_mass_error=max(r["mass_error"] for r in rows),
                cpu_s=sum(r["cpu_s"] for r in rows), wall_s=sum(r["wall_s"] for r in rows))


def exchange(data, name):
    base, test = "pairs/"+name, "pairs/exchange-"+name
    a, b = data[base], data[test]
    need(a["data"] == b["data"] and a["held_out"]["input"] == b["held_out"]["input"], "Exchange inputs")
    shape = (8,8,1 if name.startswith("scalar") else 3,1,8)
    def inputs(row, path):
        r = row["records"]["minimal"]
        with ZipFile(DEFAULT/path/"dictionaries.npz") as z:
            return (decode(z,"initial",shape), [v[0] for v in r["trajectory"]],
                    decode(z,"minimal",shape,r["summary"]["dictionary_sha256"]))
    d0, x, d = inputs(a,base)
    e0, y, e = inputs(b,test)
    diff = delta(x,d,y,e)
    left, right = (r["held_out"]["runs"]["minimal"]["trajectory"] for r in (a,b))
    diff["test_path"] = max(abs(v/w-1) for v,w in zip(left,right))
    need(d0 == e0 and max(diff.values()) < 1e-10, "Row exchange control")
    return diff


def paired(data):
    results = {}
    for name in PAIR:
        r = data["pairs/"+name]
        stats = r["records"]["minimal"]["group_stats"]
        share = fmean(s["share"] for s in stats)
        sym = fmean(s["same_codes_symmetric"] for s in stats)
        train = {k:v["summary"] for k,v in r["records"].items()}
        held = r["held_out"]["runs"]
        results[name] = dict(share=share, same_codes_symmetric=sym,
                             reduction=(1-share/sym if sym else None),
                             active=fmean(s["active"] for s in stats),
                             train={k:v["last"] for k,v in train.items()},
                             ratio={k:v["ratio"] for k,v in train.items()},
                             span={k:v["span"] for k,v in train.items()},
                             test={k:v["last"] for k,v in held.items()},
                             gap={k:v["relative_gap"] for k,v in held.items()},
                             train_cpu_s={k:v["cpu_s"] for k,v in train.items()})
    return results


def checks(data):
    rows = load_bins(DEFAULT/"bins.jsonl")
    probes = inspect_bins(rows,data)
    first = load_bins(DEFAULT/"first-bins.jsonl")
    need(len(first) == len(rows), "Original bin observations")
    for original, repeat in zip(first,rows):
        cost(original)
        old = {k:v for k,v in repeat.items() if k not in ("mass_error","probes","wall_s","cpu_s")}
        old["probes"] = [{k:v for k,v in p.items() if k not in ("weight_error","share","symmetric")}
                         for p in repeat["probes"]]
        need(old == {k:v for k,v in original.items() if k not in ("wall_s","cpu_s")},
             "Repeated probes differ")
    return dict(pairs=paired(data), exchange={k:exchange(data,k) for k in PAIR if k.endswith("3209")},
                synthetic=synthetic(read(DEFAULT/"check_pair.json")), frequency=probes,
                first_probe_cost={k:sum(r[k] for r in first) for k in ("cpu_s","wall_s")})
