"""Exact certificate checker for a parameterized family of Diophantine problems."""
import json
import re
import sys

PATTERNS = (
    r"Represent ([+-]?\d+) as a sum of three integer cubes\.?",
    r"Sum of three (?:integer )?cubes (?:for|equal to) ([+-]?\d+)\.?",
)

def target(objective):
    for pattern in PATTERNS:
        match = re.fullmatch(pattern, objective.strip(), re.I | re.ASCII)
        if match:
            return int(match[1])
    return None

def check(packet):
    n = target(packet["objective"])
    xs = packet["response"].get("certificate")
    if n is None or not isinstance(xs, list) or len(xs) != 3 or not all(type(x) is int for x in xs):
        return {"status": "unresolved", "detail": "Expected an integer target and a JSON array of three integers."}
    total = sum(x**3 for x in xs)
    if total != n:
        return {"status": "unresolved", "detail": f"The exact sum is {total}, but the objective requires {n}."}
    # The result is derived solely from the certificate. Free-form historical or novelty claims
    # are outside the theorem certified here.
    return {"status": "verified", "detail": f"Exact integer identity for the requested representation: {xs[0]}^3 + ({xs[1]})^3 + ({xs[2]})^3 = {n}.",
            "verified_claim": f"There exist three integers whose cubes sum to {n}."}

if __name__ == "__main__":
    print(json.dumps(check(json.load(sys.stdin))))
