"""Reconstruct the confirmation summary and optionally compare a fresh four-arm replay."""
import argparse
from pathlib import Path
from statistics import median

import confirm
from build import HERE, ARMS, read, require, SOURCE


def verify(rows, data):
    questions = data["questions"]
    checks = confirm.summary(questions, rows)
    for q, row in zip(questions, rows, strict=True):
        require((q["id"], q["domain"], bool(q.get("note")), sorted(q["targets"])) ==
                (row["id"], row["domain"], row["note"], row["targets"]), "Unexpected question")
        require(row["reference_hits"] <= len(q["targets"]), "Too many hits")
        if not row["flags"]:
            hits = set(row["observed"]) & set(q["targets"])
            require(len(hits) == row["reference_hits"], "Wrong coverage")
            first = bool(hits and row["observed"][0] in hits)
            entire = len(hits) == len(q["targets"])
            require(row["first"] == (first if q["targets"] else not row["observed"]), "Wrong first")
            require(row["complete"] == (entire if q["targets"] else not row["observed"]), "Wrong set")
    return checks


def compare(results, a, b, key):
    diffs = [(x[key] - y[key], x["id"])
             for x, y in zip(results[a]["rows"], results[b]["rows"], strict=True) if x["targets"]]
    return tuple(sum(d == v for d, _ in diffs) for v in (1, 0, -1)), [q for d, q in diffs if d < 0]


def show(folder, check=False):
    data = read(SOURCE/"catalogue.json")
    results = read(folder/"outcomes.json")
    if check:
        require(results == read(HERE/"native/outcomes.json"), "Changed scores, ranks or bytes")
    costs = read(folder/"cost.json")
    targets = {item["id"]: item for run in data["runs"] for item in run["attempts"]}
    print("construction_s", costs["build_s"])
    for arm in results:
        t = [x for x in costs["reads"] if x["arm"] == arm]
        require(len(t) in (1, 4) and [x["rep"] for x in t] == list(range(len(t))), "Missing rotation")
        rows = results[arm]["rows"]
        samples = [x for r in t for x in r["samples_ns"]]
        require(len(samples) == len(rows)*len(t), "Missing costs")
        stats = verify(rows, data)
        require(stats == results[arm]["summary"], "Incorrect aggregate")

        def tally(items, key="first"):
            return f"{sum(r[key] for r in items)}/{len(items)}"

        def kind(r):
            src = targets[r["targets"][0]]
            if "updated" in src:
                return "withdrawal"
            return "diagnostic" if src["check"]["status"] == "unresolved" else "supported"

        positive = [r for r in rows if r["targets"]]
        supported = [r for r in positive if kind(r) == "supported"]
        print(arm, stats)
        print("CPU-ms wall-ms total-replay-s", *(round(median(x[i] for x in samples) / 1e6, 3)
              for i in (1, 0)), round(sum(x["replay_s"] for x in t), 2))
        print("by field", {d:tally([r for r in positive if r["domain"] == d])
                           for d in sorted({r["domain"] for r in positive})})
        print("first by kind", {k:tally([r for r in positive if kind(r) == k])
                                for k in ("supported", "diagnostic", "withdrawal")})
        print("first with and without note", [tally([r for r in supported if r["note"] == n]) for n in (True,False)])
        print("single with and without note", [tally([r for r in supported if r["note"] == n
                                                       and len(r["targets"]) == 1]) for n in (True,False)])
        print("multiple", tally([r for r in positive if len(r["targets"]) > 1], "complete"))
        print("sensitivity", tally([r for r in positive if r["id"] not in {"q04","q49"}]))
    if set(ARMS) == results.keys():
        for key in ("first", "complete"):
            print(key, "notes vs receipt (wins, ties, losses), losses", *compare(results, "notes", "receipt", key))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", type=Path, help="Require equality with archived ranks and quantities")
    cli.add_argument("--development", type=Path, help="Summarize an additional measurement separately")
    args = cli.parse_args()
    show(args.check or args.development or HERE/"native", bool(args.check))
