"""Verify a packing witness and, optionally, a dual upper bound."""
import argparse
import json
from pathlib import Path
import sys


def keys(n, r, c):
    return r, c, (r+c) % n, (r+2*c) % n


def integer(value):
    return type(value) is int


def assess(data, witness, bound=None):
    n = data["modulus"]
    rows = {row[0]: row[1:] for row in data["candidates"]}
    chosen = witness["ids"]
    if not isinstance(chosen, list) or any(not integer(i) or i not in rows for i in chosen):
        raise ValueError("ids must be a list of candidate integers")
    if len(set(chosen)) != len(chosen):
        raise ValueError("repeated candidate")
    used = [set() for _ in range(4)]
    weight = 0
    for i in chosen:
        r, c, w = rows[i]
        for j, k in enumerate(keys(n, r, c)):
            if k in used[j]:
                raise ValueError(f"candidate {i} repeats resource {(j, k)}")
            used[j].add(k)
        weight += w
    result = {"admissible": True, "lower_bound": weight, "size": len(chosen)}
    if bound is None:
        return result
    denom = bound["denominator"]
    prices = bound["prices"]
    if not integer(denom) or denom < 1:
        raise ValueError("denominator must be a positive integer")
    if not isinstance(prices, list) or len(prices) != 4:
        raise ValueError("prices must have four rows")
    for row in prices:
        if not isinstance(row, list) or len(row) != n:
            raise ValueError("each price row must have modulus many entries")
        if any(not integer(p) or p < 0 for p in row):
            raise ValueError("prices must be nonnegative integers")
    for i, (r, c, w) in rows.items():
        paid = sum(prices[j][k] for j, k in enumerate(keys(n, r, c)))
        if paid < denom*w:
            raise ValueError(f"underpriced candidate {i}")
    result["upper_bound"] = sum(map(sum, prices)) // denom
    result["optimality_certified"] = result["upper_bound"] == weight
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("witness", type=Path)
    parser.add_argument("--instance", type=Path, default=Path(__file__).with_name("instance.json"))
    parser.add_argument("--bound", type=Path)
    args = parser.parse_args()
    try:
        result = assess(
            json.loads(args.instance.read_text()),
            json.loads(args.witness.read_text()),
            json.loads(args.bound.read_text()) if args.bound else None,
        )
    except (KeyError, ValueError, TypeError, OSError) as error:
        print(json.dumps({"admissible": False, "error": str(error)}))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
