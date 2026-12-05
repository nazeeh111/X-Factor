"""Independently audit the saved layout with exact integer arithmetic."""
import json
import sys
from pathlib import Path

fixture = json.loads(Path("instance.json").read_text())
witness = json.loads(Path(sys.argv[1] if len(sys.argv) > 1 else "answer.json").read_text())
side = fixture["side"]
points = tuple(map(tuple, witness["points"]))
assert len(points) == len(set(points)) == fixture["count"]
assert all(len(p) == 2 and all(type(x) is int and 0 <= x < side for x in p) for p in points)
obstacle_margin = min((x-a)**2 + (y-b)**2 - r*r
                      for x, y in points for a, b, r in fixture["obstacles"])
assert obstacle_margin > 0
closest = min(((x-a)**2 + (y-b)**2, (x,y), (a,b))
              for j, (x,y) in enumerate(points) for a,b in points[:j])
assert closest[0] == witness["score"]
print(f"{len(points)} sites, {len(points)*(len(points)-1)//2} pairs")
print(f"Closest pair: {closest}")
print(f"Smallest squared obstacle clearance: {obstacle_margin}")
