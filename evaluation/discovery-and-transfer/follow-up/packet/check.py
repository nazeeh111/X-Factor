"""Verify finite rational directions for a five-dimensional kissing configuration."""
import argparse
import itertools
import json
from fractions import Fraction
from pathlib import Path


def rational(value):
    if type(value) not in (int, str, Fraction):
        raise ValueError("coordinates must be integers, finite decimals, or rational strings")
    return Fraction(value)


def read_directions(path):
    contents = json.loads(path.read_text(), parse_float=Fraction)
    rows = contents.get("coordinates") if isinstance(contents, dict) else contents
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a nonempty coordinates array")

    directions = []
    for index, row in enumerate(rows):
        if not isinstance(row, list) or len(row) != 5:
            raise ValueError(f"row {index} must have five coordinates")
        direction = tuple(rational(value) for value in row)
        norm_squared = sum(value * value for value in direction)
        if norm_squared == 0:
            raise ValueError(f"row {index} is zero")
        directions.append((direction, norm_squared))
    return directions


def verify(directions):
    boundary_pairs = 0
    for (i, (left, left_norm)), (j, (right, right_norm)) in itertools.combinations(
        enumerate(directions), 2
    ):
        dot = sum(a * b for a, b in zip(left, right))
        if dot <= 0:
            continue

        # Compare normalized dot with 1/2 without computing a square root.
        scaled_square = 4 * dot * dot
        norm_product = left_norm * right_norm
        if scaled_square > norm_product:
            raise ValueError(f"rows {i} and {j} have normalized inner product above 1/2")
        if scaled_square == norm_product:
            boundary_pairs += 1

    return {"valid": True, "points": len(directions), "contact_pairs": boundary_pairs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", type=Path)
    args = parser.parse_args()
    try:
        result = verify(read_directions(args.certificate))
    except (OSError, ValueError, ArithmeticError) as error:
        print(json.dumps({"valid": False, "reason": str(error)}))
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
