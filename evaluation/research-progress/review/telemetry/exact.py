"""Compile and run the independent propagation-and-enumeration decision checker."""

import argparse
import json
from pathlib import Path
import subprocess
import tempfile


def run(path, threshold, witness_file=None):
    instance = json.loads(path.read_text())
    if instance["choose_per_bay"] != 3 or instance["minimum_families_per_bay"] != 2:
        raise ValueError("Exact checker supports three devices and two families per bay")
    bays = {bay: i for i, bay in enumerate(instance["bays"])}
    families = {family: i for i, family in enumerate(sorted({d["family"] for d in instance["devices"]}))}
    names = [d["id"] for d in instance["devices"]]
    indices = {name: i for i, name in enumerate(names)}
    rows = [
        [
            len(bays), len(instance["pairs"]), instance["cost_limit"], instance["fast_limit"],
            threshold, len(names), len(instance["conflicts"]),
        ]
    ]
    rows.extend(
        [bays[d["bay"]], families[d["family"]], d["cost"], d["fast"], *d["margins"]]
        for d in instance["devices"]
    )
    rows.extend([indices[a], indices[b]] for a, b in instance["conflicts"])
    wire = "".join(" ".join(map(str, row)) + "\n" for row in rows)
    source = Path(__file__).resolve().with_name("independent.cc")
    with tempfile.TemporaryDirectory(prefix=".build-", dir=source.parent) as workspace:
        binary = Path(workspace) / "independent"
        subprocess.run(["c++", "-std=c++17", "-O3", str(source), "-o", str(binary)], check=True)
        result = subprocess.run([str(binary)], input=wire, text=True, stdout=subprocess.PIPE, check=True)
    lines = result.stdout.splitlines()
    print(lines[0])
    if lines[0] == f"FEASIBLE {threshold}":
        witness = {"devices": [names[int(index)] for index in lines[1].split()]}
        document = json.dumps(witness, sort_keys=True) + "\n"
        if witness_file:
            witness_file.write_text(document)
        print(document, end="")
        return True
    if lines[0] != f"INFEASIBLE {threshold}":
        raise ValueError("Unexpected output from exact checker")
    return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instance", type=Path)
    parser.add_argument("threshold", type=int)
    parser.add_argument("--expect", choices=["feasible", "infeasible"], required=True)
    parser.add_argument("--witness", type=Path)
    args = parser.parse_args()
    feasible = run(args.instance, args.threshold, args.witness)
    raise SystemExit(0 if feasible == (args.expect == "feasible") else 1)
