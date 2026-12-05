import json
from pathlib import Path

case = json.loads(Path("instance.json").read_text())
answer = json.loads(Path("answer.json").read_text())
points = [tuple(p) for p in answer["points"]]
assert len(set(points)) == len(points) == case["count"]
assert all(type(z) is int and 0 <= z < case["side"] for p in points for z in p)

def distance(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))

margin = min(distance(p, (x, y)) - r * r for p in points
             for x, y, r in case["obstacles"])
closest = sorted((distance(a, b), a, b) for i, a in enumerate(points)
                 for b in points[:i])
assert margin > 0 and closest[0][0] == answer["score"]
number_of_minima = sum(d == answer["score"] for d, _, _ in closest)
print(f"{len(points)} points, {len(closest)} pairs, {number_of_minima} closest pairs")
print(f"closest squared distance and representative pair {closest[0]}")
print(f"minimum obstacle squared clearance {margin}")
