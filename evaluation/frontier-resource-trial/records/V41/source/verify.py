"""Recalculate geometric statistics directly from the fixture and witness."""
import json
import sys
from pathlib import Path

fixture = json.loads(Path("instance.json").read_text())
witness = json.loads(Path(sys.argv[1] if len(sys.argv) > 1 else "answer.json").read_text())
points = witness["points"]
assert len(points) == fixture["count"]
assert all(len(p) == 2 and all(type(t) is int and 0 <= t < fixture["side"] for t in p) for p in points)
pairs = sorted(((x-a)**2 + (y-b)**2, [x,y], [a,b])
               for i, (x,y) in enumerate(points) for a,b in points[i+1:])
obstacle_margin = min((x-a)**2 + (y-b)**2 - r*r
                      for x,y in points for a,b,r in fixture["obstacles"])
assert obstacle_margin > 0
assert pairs[0][0] == witness["score"] > 0
print(f"{len(points)} sites, {len(pairs)} pairs, minimum pair {pairs[0]}; minimum squared obstacle margin {obstacle_margin}")
