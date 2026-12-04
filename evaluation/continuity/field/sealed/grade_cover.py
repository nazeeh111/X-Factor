#!/usr/bin/env python3
"""Independent incidence-based checker for the frozen covering-design trial."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import sys

N_POINTS = 85
BLOCK_SIZE = 24
BASELINE = 75


def grade(raw):
    masks = []
    incidence = defaultdict(int)
    for row, content in enumerate(raw.decode("ascii").splitlines(), 1):
        if not content.strip():
            continue
        tokens = content.split()
        if len(tokens) != BLOCK_SIZE or any(re.fullmatch("[0-9]+", token) is None for token in tokens):
            raise ValueError(f"line {row} does not contain exactly {BLOCK_SIZE} integer tokens")
        mask = 0
        for token in tokens:
            point = int(token)
            if not 1 <= point <= N_POINTS:
                raise ValueError(f"line {row}: point outside 1..{N_POINTS}")
            bit = 1 << point
            if mask & bit:
                raise ValueError(f"line {row}: repeated point")
            mask |= bit
            incidence[point] |= 1 << len(masks)
        masks.append(mask)
    if not masks or len(set(masks)) != len(masks):
        raise ValueError("empty or duplicate block family")
    missing = 0
    witness = None
    for a, b, c in combinations(range(1, N_POINTS + 1), 3):
        if not (incidence[a] & incidence[b] & incidence[c]):
            missing += 1
            if witness is None:
                witness = [a, b, c]
    return {
        "sha256": sha256(raw).hexdigest(),
        "blocks": len(masks),
        "missing": missing,
        "first_missing": witness,
        "valid_cover": missing == 0,
        "primary_improvement": max(0, BASELINE - len(masks)) if missing == 0 else 0,
    }


def main():
    results = []
    for name in sys.argv[1:]:
        try:
            result = grade(Path(name).read_bytes())
        except (OSError, ValueError, UnicodeError) as error:
            result = {"error": str(error), "primary_improvement": 0}
        results.append({"file": name, **result})
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
