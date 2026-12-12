"""Check the complete paired trial table, then print medians and within-pair counts."""
import json
import math
from pathlib import Path
from statistics import median
import sys

from compare import design, HERE, MODES


def score(path):
    records = list(map(json.loads, path.read_text().splitlines()))
    if [(r["case"], r["mode"], r["block"]) for r in records] != list(design()):
        raise ValueError("Expected all three rotations, in order")
    by_arm = {}
    for name, processes in zip(MODES, (3, 2, 1)):
        rows = [r for r in records if r["mode"] == name]
        by_arm[name] = rows
        for r in rows:
            if (r["ledger"] is not (name != "direct") or r["processes"] != processes
                    or (r["packet_bytes"] > 0) != (name == "packet")
                    or any(not math.isfinite(r[k]) or r[k] <= 0 for k in ("wall_s", "cpu_s"))):
                raise ValueError(f"Invalid observation {r}")
    for group in zip(*by_arm.values()):
        if len({(r["case"],r["block"],r["certificate_sha256"]) for r in group}) != 1:
            raise ValueError("Unpaired evidence")
    for arm, rows in by_arm.items():
        print(arm, {k: median(r[k] for r in rows) for k in ("cpu_s","wall_s","packet_bytes","processes")})
    for key in ("wall_s","cpu_s"):
        diffs = [p[key] - r[key] for p, r in zip(by_arm["packet"], by_arm["record"])]
        print(key, "faster in", sum(v > 0 for v in diffs), "of", len(diffs),
              "median paired saving", round(median(diffs),5))


if __name__ == "__main__":
    score(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"observations.jsonl")
