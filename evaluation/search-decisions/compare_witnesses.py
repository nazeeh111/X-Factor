"""Compare the submitted constructions after scoring, up to elementary symmetries."""
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def normalized_distance(left, right):
    a = [Fraction(value, sum(left)) for value in left]
    b = [Fraction(value, sum(right)) for value in right]
    return min(sum(abs(x-y) for x, y in zip(a, candidate)) for candidate in (b, b[::-1]))


def sign_distance(left, right):
    # Transposition, global sign, and alternating row and column signs preserve |det|.
    return min(sum(x != sign*y*alternating**i for i, (x, y) in enumerate(zip(left, candidate)))
               for candidate in (right, right[::-1]) for sign in (1, -1) for alternating in (1, -1))


def compare():
    rows = json.loads((ROOT / "results.json").read_text())
    output = []
    for case, field in (("a", "heights"), ("b", "diagonals")):
        witnesses = {}
        for row in rows:
            if row["case"] == case and row["score"] is not None:
                arm = row["arm"]
                document = json.loads((ROOT / "certificates" / f"{case}-{arm}.json").read_text())
                witnesses[arm] = document.get("certificate", document)[field]
        for first, second in combinations(witnesses, 2):
            left, right = witnesses[first], witnesses[second]
            result = {"case": case, "arms": [first, second]}
            if case == "a":
                distance = normalized_distance(left, right)
                result.update(normalized_l1_exact=str(distance), normalized_l1_approx=float(distance))
            else:
                result["sign_changes_after_symmetry"] = sign_distance(left, right)
            output.append(result)
    return output


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
