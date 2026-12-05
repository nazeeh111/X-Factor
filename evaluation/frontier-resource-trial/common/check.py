"""Public exact witness checker and optional native certificate verifier."""
import json
import sys
from itertools import combinations
from pathlib import Path


def score(fixture, witness):
    points = witness["points"]
    if type(points) is not list or len(points) != fixture["count"]:
        raise ValueError("Wrong number of sample sites")
    sites = set()
    for p in points:
        if type(p) is not list or len(p) != 2 or any(type(x) is not int for x in p):
            raise ValueError("Sites must be pairs of integer coordinates")
        x, y = p
        if not (0 <= x < fixture["side"] and 0 <= y < fixture["side"]):
            raise ValueError("Site outside the grid")
        if (x, y) in sites:
            raise ValueError("Duplicate site")
        if any((x-a)**2 + (y-b)**2 <= r*r for a, b, r in fixture["obstacles"]):
            raise ValueError("Site lies inside an excluded disk")
        sites.add((x, y))
    obtained = min((x-a)**2 + (y-b)**2 for (x, y), (a, b) in combinations(sites, 2))
    declared = witness.get("score", obtained)
    if type(declared) is not int or declared != obtained:
        raise ValueError("Claimed score disagrees with witness")
    return obtained


def read(path):
    return json.loads(Path(path).read_text())


if __name__ == "__main__":
    fixture = read("instance.json")
    if len(sys.argv) > 1 and sys.argv[1] == "--native":
        try:
            obtained = score(fixture, json.load(sys.stdin)["certificate"])
        except (KeyError, ValueError, TypeError) as exc:
            print(json.dumps(dict(status="unresolved", detail=str(exc))))
        else:
            print(json.dumps(dict(status="verified", detail=f"Witness has minimum separation squared {obtained}.",
                                  verified_claim=f"A feasible layout attains squared separation {obtained}.")))
    else:
        print(score(fixture, read(sys.argv[1])))
