"""Recompute the timing comparisons from the original job records. No subprocesses."""
import json
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from replay import REDUCED, TREES, check

RECORDS = {
    "cache/observations.json": "9fb333cc79f5b38ff23983556f2f053e7d630a4e129c331a0d0fe18d3addf856",
    "cache/times.jsonl": "c1f2aaaa9bbb78e00c4c7f701a815867add77dcc355ca4b8c96658bce2adfaba",
    "sets/observations.json": "dec4ae81b21a3f1cfdf6036ec1f1d4b7297b93e10afde0137cf59871107af49b",
    "sets/costs.jsonl": "722eb576fa7f94497b0759b586dea54bcb1fbe4d9baf7214364cec87aacbed2e",
}


def require(value, message):
    if not value:
        raise ValueError(message)


def read(folder):
    name = "times" if folder == "cache" else "costs"
    events = json.loads((HERE / folder / "observations.json").read_bytes())
    rows = {}
    for line in (HERE / folder / (name + ".jsonl")).read_text().splitlines():
        record = json.loads(line)
        tag = record["name"]
        require(tag not in rows and record["exit"] == 0 and
                all(math.isfinite(record[k]) and record[k] > 0 for k in ("cpu", "elapsed")), tag)
        rows[tag] = record
    extras = events.keys() - rows.keys()
    require(extras == ({"v32-3-1", "gen37-0"} if folder == "cache" else set()), "Unaccounted attempts")
    if folder == "cache":
        require(not events["v32-3-1"] and events["gen37-0"][-1] == "225000 nodes 539.697 seconds",
                "Missing interrupted runs")
    return rows, events


def compare(folder, bound, order, rows, logs):
    build = folder == "cache"
    totals = {n: [0., 0., 0.] for n in sorted(set(order))}
    for i, n in enumerate(order):
        suffix = f"{bound}-{i}-{n}"
        source = ("g" if build else "gen") + suffix
        target = ("v" if build else "ver") + suffix
        if target == "v32-3-1":
            target += "-replay"
        tree = ("ball-" if build else "b") + suffix + ".tree"
        expected = TREES[bound] if build or n == "0" else REDUCED
        for idx, tag in enumerate((source, target)):
            entry = rows.pop(tag)
            argv = entry["command" if build else "cmd"]
            require(argv == [("./gen", "./ver")[idx] + n, "input.txt", str(bound), tree], "Wrong pairing")
            if not build:
                require(entry["digest"] == expected, "Different certificate")
            totals[n][idx] += entry["cpu"]
            totals[n][2] += entry["elapsed"]
        lines = logs[source]
        header = next(line for line in lines if line.startswith("H "))
        nodes = int(re.search(r" nodes (\d+) ", header).group(1))
        require(header.startswith(f"H 1782 budget {bound} ") and " open 0 " in header and
                any(x.startswith(f"Verified H 1782 budget {bound} nodes {nodes} ") for x in logs[target]),
                "No complete check")
        if build and n == "1":
            for tag in (source, target):
                require(re.fullmatch(r"Hits [1-9]\d* bytes [1-9]\d*", logs[tag][-1]), "Missing cache cost")
    control = totals["0"]
    for n, (gen, ver, wall) in totals.items():
        print(f"{folder} {bound} variant {n}  generation {gen:.6f}  verification {ver:.6f}  "
              f"combined {gen+ver:.6f}  elapsed sum {wall:.3f}  "
              f"generation change {gen/control[0]-1:+.2%}  verification change {ver/control[1]-1:+.2%}")
    return totals


def main():
    for name, digest in RECORDS.items():
        check(HERE / name, digest)
    for family in ("cache", "sets"):
        records, logs = read(family)
        if family == "cache":
            first = compare(family, 30, "0110", records, logs)
            compare(family, 32, "1001", records, logs)
            require(all(first["1"][i] > .9 * first["0"][i] for i in (0,1)), "Revisit cache decision")
            require(len(records) == 6, "Missing support jobs")
        else:
            first = compare(family, 30, "012210", records, logs)
            require(all(first[n][0] > .9 * first["0"][0] for n in ("1","2")), "Revisit width decision")
            for key in ("parts28", "full28", "resume28"):
                require(records[key]["digest"] == TREES[28], "Changed partition replay")
            require(len(records) == 12, "Missing support jobs")
        for build in (True, False):
            keep = [r for k, r in records.items() if k.startswith(("build", "compile")) == build]
            print(f"{family} {'build' if build else 'controls'} {len(keep)} jobs  "
                  f"CPU {sum(r['cpu'] for r in keep):.6f}  elapsed sum {sum(r['elapsed'] for r in keep):.3f}")
    print("No variant passed the 10% screen at 30. Interrupted 32 check has unknown cost.")
    print("First search at 37 lost after at least 539.697 process CPU seconds.")


if __name__ == "__main__":
    main()
