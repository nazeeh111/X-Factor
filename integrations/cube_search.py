"""Exhaust a finite cube of integer triples for research on sums of cubes."""
import json
import sys
from three_cubes import target

def search(packet):
    n = target(packet["objective"])
    radius = packet["input"].get("radius")
    if n is None or type(radius) is not int or not 0 <= radius <= 500:
        return {"error":"Requires a supported sum-of-cubes objective and integer radius from 0 to 500."}
    cubes = {x**3:x for x in range(-radius, radius+1)}
    pairs = 0
    for a in range(-radius, radius+1):
        for b in range(a, radius+1):
            pairs += 1
            c = cubes.get(n-a**3-b**3)
            if c is not None and c >= b:
                return {"witness":[a,b,c], "radius":radius, "pairs_checked":pairs}
    return {"witness":None,"radius":radius,"pairs_checked":pairs,
            "scope":"All three bases lie in the closed symmetric interval. Larger bases remain open."}

if __name__ == "__main__":
    print(json.dumps(search(json.load(sys.stdin))))
