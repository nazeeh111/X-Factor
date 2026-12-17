"""Run every review check from scratch. Argument is the path to the depth archive."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PINS = {
    "cells.jsonl": "002593e0abb0266d461f94b196f7701a90a313117cc02715eee7c3b647dba939",
    "verify.cpp": "ea400d74e1bf7f61ab99cec290fec5260ae6c6bd761c93fc77989bbc88aad018",
}
STEPS = (("checks.py", False), ("witness.py", False), ("plane.py", False),
         ("paths.py", False), ("general.py", False), ("adaptive.py", False),
         ("parentcheck.py", True), ("trees.py", True))


def records(depth):
    for name, expected in PINS.items():
        if sha256((depth/name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unreviewed version of {name}")
    for name, uses_depth in STEPS:
        cmd = [sys.executable, "-IBS", str(ROOT/name)]
        if uses_depth:
            cmd.append(str(depth))
        with subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              text=True) as proc:
            for row in proc.stdout:
                item = json.loads(row)
                print(json.dumps(item, sort_keys=True), flush=True)
                yield item
            if proc.wait():
                raise ValueError(f"Failure in {name}")


def validate(data):
    phases = ["boundary", "small", "grid", "witness", *(["planar"]*4), "paths", "general",
              "adaptive", "parentcheck", "build", "invalid_controls", *(["depth"]*24), "all_trees"]
    if [r["phase"] for r in data] != phases:
        raise ValueError("Missing stages")
    by_depth = [r for r in data if r["phase"] == "depth"]
    if [r["q"] for r in by_depth] != list(range(24, 0, -1)):
        raise ValueError("Missing depths")
    total = data[-1]
    for field in ("interior", "ordinary", "strict", "diagram_points", "rerouted"):
        if sum(r[field] for r in by_depth) != total[field]:
            raise ValueError("Incorrect count for "+field)
    if any(r["cpu"] < 0 or r["elapsed"] <= 0 for r in data):
        raise ValueError("Invalid timing")
    if data[12]["source"] != sha256((ROOT/"incidence.cpp").read_bytes()).hexdigest():
        raise ValueError("Changed incidence implementation")
    return [{k: v for k, v in row.items() if k not in ("cpu", "elapsed")} for row in data]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise ValueError("Expected the path to evaluation/frontiers/depth")
    checked = validate(list(records(Path(sys.argv[1]).resolve())))
    receipt = ROOT/"RESULTS.jsonl"
    if receipt.exists():
        expected = validate([json.loads(x) for x in receipt.read_text().splitlines()])
        if checked != expected:
            raise ValueError("Outcomes differ from recorded review")
