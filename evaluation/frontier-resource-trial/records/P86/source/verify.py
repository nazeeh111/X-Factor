"""Independently recheck a recorded lattice witness and report its tight pairs."""
import json
import sys
from itertools import combinations

with open("instance.json") as infile:
    fixture = json.load(infile)
with open(sys.argv[1]) as infile:
    witness = json.load(infile)
points = witness["points"]
side = fixture["side"]
assert len(points) == len({tuple(point) for point in points}) == fixture["count"]
assert all(len(point) == 2 for point in points)
assert all(type(x) is int and 0 <= x < side for point in points for x in point)
clearance = min(
    (p[0] - x) ** 2 + (p[1] - y) ** 2 - r ** 2
    for p in points for x, y, r in fixture["obstacles"]
)
assert clearance > 0
distances = [
    (sum((x - y) ** 2 for x, y in zip(p, q)), p, q)
    for p, q in combinations(points, 2)
]
minimum = min(d for d, _, _ in distances)
assert type(witness["score"]) is int and minimum == witness["score"]
print(f"score={minimum}, pairs_checked={len(distances)}, disk_slack={clearance}")
print("closest pair example:", next((p, q) for d, p, q in distances if d == minimum))
