"""Enumerate installations and evaluate the two supplied records."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path

ENDPOINT = 22
COUNTS = {1: 2, 2: 4, 4: 2, 6: 3, 8: 2, 9: 3, 11: 2, 13: 2, 16: 1}


def occ_mask(sites):
    return sum(1 << x for x in sites)


def pair_count(mask, distance):
    return (mask & (mask >> distance)).bit_count()


def pair_candidates():
    for inner in combinations(range(1, ENDPOINT), 7):
        sites = (0, *inner, ENDPOINT)
        mask = occ_mask(sites)
        if all(pair_count(mask, d) == n for d, n in COUNTS.items()):
            yield sites


def save(path, data):
    target = Path(path)
    body = json.dumps(data, indent=2) + "\n"
    if not target.exists() or body != target.read_text():
        target.write_text(body)


def solve():
    candidates = list(pair_candidates())
    initial = [world for world in candidates if ENDPOINT - 2 in world]
    save("initial.json", {"worlds": initial})
    if not Path("SERVICE.md").exists():
        return

    # Stencil index 2 is measured from the keyed left end in the signed record.
    worlds = [w for w in candidates if 2 in w and pair_count(occ_mask(w), 12) == 0]
    if not worlds:
        raise ValueError("Corrected record has no solutions")
    classes = defaultdict(list)
    for w in worlds:
        mask = occ_mask(w)
        signature = tuple(pair_count(mask, d) for d in range(1, ENDPOINT + 1))
        classes[signature].append(w)
    windows = {"W": {8, 15, 16}, "T": {4, 6, 12}, "U": {3, 4, 6}, "V": {4, 8, 11}}
    costs = {"L3": 1, "W": 1, "T": 4, "U": 6, "V": 2}
    responses = {"L3": [pair_count(occ_mask(w), 3) for w in worlds]}
    for name, sites in windows.items():
        responses[name] = [len(sites.intersection(w)) for w in worlds]
    scores = {
        name: (max(Counter(values).values()), costs[name])
        for name, values in responses.items()
    }
    occupied = sum(17 in w for w in worlds)
    site17 = "always" if occupied == len(worlds) else "sometimes" if occupied else "never"
    save("final.json", {
        "worlds": worlds,
        "retained_old": len(set(initial).intersection(worlds)),
        "site17": site17,
        "full_pairs": [group for group in classes.values() if len(group) > 1],
        "responses": responses,
        "winners": [name for name, score in scores.items() if score == min(scores.values())],
    })


if __name__ == "__main__":
    solve()
