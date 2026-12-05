import itertools
import json
from pathlib import Path

instance = json.loads(Path("instance.json").read_text())
witness = json.loads(Path("answer.json").read_text())
points = [tuple(point) for point in witness["points"]]
assert len(points) == len(set(points)) == instance["count"]
assert all(type(z) is int and 0 <= z < instance["side"] for p in points for z in p)
clearances = [
    (a - x)**2 + (b - y)**2 - r*r
    for a, b in points
    for x, y, r in instance["obstacles"]
]
assert min(clearances) > 0
pairs = [((a-x)**2 + (b-y)**2, (a,b), (x,y)) for (a,b), (x,y) in itertools.combinations(points, 2)]
minimum = min(pairs)[0]
assert minimum == witness["score"]
print(f"count={len(points)} pairs={len(pairs)} minimum={minimum} obstacle_clearance_squared_margin={min(clearances)}")
print("closest pairs:", [(p,q) for d,p,q in pairs if d == minimum])
