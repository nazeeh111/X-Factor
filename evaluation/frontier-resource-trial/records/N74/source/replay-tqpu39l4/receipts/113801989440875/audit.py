"""Independently recompute all coordinates, obstacle clearances, and distances."""
import json
import sys
from pathlib import Path

fixture = json.loads(Path("instance.json").read_text())
witness = json.loads(Path(sys.argv[1] if len(sys.argv) > 1 else "answer.json").read_text())
sites = witness["points"]
assert len(sites) == len(set(map(tuple, sites))) == fixture["count"]
clearances = []
distances = []
for i, (x, y) in enumerate(sites):
    assert type(x) is int and type(y) is int
    assert 0 <= x < fixture["side"] and 0 <= y < fixture["side"]
    for u, v, r in fixture["obstacles"]:
        clearances.append((x-u)**2 + (y-v)**2 - r*r)
    for u, v in sites[:i]:
        distances.append(((x-u)**2 + (y-v)**2, [u, v], [x, y]))
assert len(distances) == len(sites)*(len(sites)-1)//2
assert min(clearances) > 0
near = min(distances)
assert witness["score"] == near[0]
print(f"{len(sites)} distinct valid sites, {len(distances)} pairs, "
      f"minimum squared distance {near[0]} at {near[1]} and {near[2]}, "
      f"minimum obstacle squared-clearance margin {min(clearances)}")
