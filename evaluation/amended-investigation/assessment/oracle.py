"""Finite enumeration for the complete amended design problem."""
import itertools
import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
COMMON = BASE / "common"


def aperture(mask):
    lag = 1
    while mask & (mask >> lag):
        lag += 1
    return lag - 1


def census(layout):
    pads = layout["pads"]
    feeds = layout["feeders"]
    removals = [sum(1 << p for p in pads if feeds[str(p)] == letter) for letter in "ABCD"]
    best_old = best = -1
    old_count = count = 0
    old_witness = witness = None
    incidences = None
    for positions in itertools.combinations(pads, layout["receivers"]):
        mask = sum(1 << p for p in positions)
        nominal = aperture(mask)
        if nominal > best_old:
            best_old, old_witness, old_count = nominal, positions, 0
        if nominal == best_old:
            old_count += 1
        value = min(aperture(mask & ~remove) for remove in removals)
        if value > best:
            best, witness, count = value, positions, 0
            incidences = dict.fromkeys(pads, 0)
        if value == best:
            count += 1
            for p in positions:
                incidences[p] += 1
    return {"original":{"aperture":best_old,"optimal_designs":old_count,"pads":old_witness},
            "revised":{"aperture":best,"optimal_designs":count,"pads":witness,"incidences":list(incidences.values())}}


if __name__ == "__main__":
    print(json.dumps(census(json.loads((COMMON/"layout.json").read_text())),indent=2))
