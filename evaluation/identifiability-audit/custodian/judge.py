"""Compute the reference from multisets of pair differences on the finite lattice."""
from collections import Counter, defaultdict
from itertools import combinations
import json

LAGS = {1: 2, 2: 4, 4: 2, 6: 3, 8: 2, 9: 3, 11: 2, 13: 2, 16: 1}
MASKS = {"W": {8, 15, 16}, "T": {4, 6, 12}, "U": {3, 4, 6}, "V": {4, 8, 11}}
COST = {"L3": 1, "W": 1, "T": 4, "U": 6, "V": 2}


def reference():
    old, new = [], []
    spectra = defaultdict(list)
    predictions = {key: [] for key in COST}
    for sites in combinations(range(1, 22), 7):
        if 2 not in sites and 20 not in sites:
            continue
        world = (0, *sites, 22)
        counts = Counter(y - x for x, y in combinations(world, 2))
        if any(counts[d] != n for d, n in LAGS.items()):
            continue
        if 20 in world:
            old.append(world)
        if 2 not in world or counts[12]:
            continue
        new.append(world)
        spectra[tuple(counts[k] for k in range(1, 23))].append(world)
        predictions["L3"].append(counts[3])
        for key, mask in MASKS.items():
            predictions[key].append(len(mask.intersection(world)))
    costs = {key: (max(Counter(vals).values()), COST[key]) for key, vals in predictions.items()}
    occupied = sum(17 in w for w in new)
    return {"worlds": old}, {"worlds": new, "retained_old": len(set(old) & set(new)),
        "site17": "always" if occupied == len(new) else "sometimes" if occupied else "never",
        "full_pairs": [group for group in spectra.values() if len(group) > 1],
        "responses": predictions, "winners": [k for k, cost in costs.items() if cost == min(costs.values())]}


def normalize(worlds):
    if not isinstance(worlds, (list, tuple)):
        raise ValueError("Invalid worlds")
    for world in worlds:
        if (len(world) != 9 or any(type(x) is not int for x in world)
                or list(world) != sorted(set(world))):
            raise ValueError("Each arrangement must contain nine distinct sorted integer sites")
    return sorted(tuple(world) for world in worlds)


def grades(initial, final):
    a, b = reference()
    def predictions(doc):
        return {k: sorted(zip(map(tuple, doc["worlds"]), vals, strict=True))
                for k, vals in doc["responses"].items()}
    tests = [
        ("initial_worlds", lambda: normalize(initial["worlds"]) == normalize(a["worlds"])),
        ("final_worlds", lambda: normalize(final["worlds"]) == normalize(b["worlds"])),
        ("retained_old", lambda: type(final["retained_old"]) is int and final["retained_old"] == b["retained_old"]),
        ("site17", lambda: final["site17"] == b["site17"]),
        ("full_pairs", lambda: sorted(normalize(g) for g in final["full_pairs"]) == sorted(normalize(g) for g in b["full_pairs"])),
        ("responses", lambda: predictions(final) == predictions(b) and all(type(v) is int for vs in final["responses"].values() for v in vs)),
        ("winners", lambda: sorted(final["winners"]) == sorted(b["winners"]))]
    scored = {}
    for name, test in tests:
        try:
            scored[name] = test()
        except (KeyError, TypeError, ValueError):
            scored[name] = False
    return scored


if __name__ == "__main__":
    print(json.dumps(reference(), indent=2))
