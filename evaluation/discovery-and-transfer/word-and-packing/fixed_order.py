#!/usr/bin/env python3
"""Compute the exact shortest superpermutation in a specified rotation-block family."""
import argparse
import json
from math import factorial
from pathlib import Path


def rotation_blocks(word):
    if not isinstance(word, str) or not word:
        raise ValueError("expected a nonempty word string")
    n = len(set(word))
    windows = []
    seen = set()
    for pos in range(len(word) - n + 1):
        window = word[pos:pos + n]
        if len(set(window)) == n:
            if window in seen:
                raise ValueError("a permutation occurs more than once")
            seen.add(window)
            windows.append((pos, window))
    if len(seen) != factorial(n):
        raise ValueError("the word omits a permutation of its alphabet")

    blocks = []
    for start in range(0, len(windows), n):
        group = windows[start:start + n]
        for (pos, left), (next_pos, right) in zip(group, group[1:]):
            if next_pos != pos + 1 or right != left[1:] + left[:1]:
                raise ValueError("the permutation windows do not form intact rotation blocks")
        blocks.append([window for _, window in group])
    return blocks


def transition(left, right):
    # Distinct rotation blocks share no permutation, hence overlap by < n symbols.
    n = len(left)
    return next(shift for shift in range(1, n + 1) if left[shift:] == right[:n - shift])


def shortest(word):
    blocks = rotation_blocks(word)
    n = len(blocks[0])
    # cost[j] is the shortest prefix ending with orientation j of this block.
    cost = [2 * n - 1] * n
    for previous, current in zip(blocks, blocks[1:]):
        # A block starting at rotation i ends at rotation i-1, cyclically.
        cost = [
            min(cost[i] + transition(previous[i - 1], first) for i in range(n)) + n - 1
            for first in current
        ]
    return {
        "alphabet_size": n,
        "blocks": len(blocks),
        "input_length": len(word),
        "minimum_length": min(cost),
        "scope": "Fixed input block order, all cyclic starting rotations, "
                 "intact forward blocks, maximum suffix-prefix overlap.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path, help='JSON object with a "word" string')
    args = parser.parse_args()
    try:
        data = json.loads(args.candidate.read_text())
        result = shortest(data.get("word") if isinstance(data, dict) else None)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    print(json.dumps(result, indent=2))
