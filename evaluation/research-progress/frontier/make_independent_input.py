"""Generate canonical blocker rows from an edge list, with optional radius controls."""

import argparse
import hashlib
import json
from collections import Counter
from itertools import combinations
from pathlib import Path

INCUMBENT_DIGEST = "217065d6ba028419f699e1088105ba0e42bbe88332d79c4df24fce0202574b54"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path)
    parser.add_argument("--pinned", action="store_true")
    args = parser.parse_args()
    raw = args.graph.read_bytes()
    if args.pinned and hashlib.sha256(raw).hexdigest() != INCUMBENT_DIGEST:
        parser.error("incumbent hash mismatch")
    payload = json.loads(raw)
    if isinstance(payload, dict):
        payload = payload["edges"]
    vertices = 256
    steps = tuple(1 << index for index in range(8))
    host = {(v, v ^ step) for v in range(vertices) for step in steps if v < (v ^ step)}
    present = {tuple(sorted(edge)) for edge in payload}
    if len(present) != len(payload) or not present <= host:
        parser.error("subgraph has duplicate or invalid edges")
    edge_ids = {edge: index for index, edge in enumerate(sorted(present))}
    absent = sorted(host - present)

    blockers = []
    for u, v in absent:
        row = []
        for step in steps:
            if step == (u ^ v):
                continue
            x, y = u ^ step, v ^ step
            triple = (tuple(sorted(pair)) for pair in ((u, x), (v, y), (x, y)))
            ids = [edge_ids.get(edge) for edge in triple]
            if None not in ids:
                row.append(sorted(ids))
        if len(set(sum(row, []))) != 3 * len(row):
            raise ValueError("blockers for one edge must be disjoint")
        blockers.append(sorted(row))

    squares = Counter()
    for v in range(vertices):
        for i, j in combinations(steps, 2):
            if v & (i | j):
                continue
            face = ((v, v+i), (v, v+j), (v+i, v+i+j), (v+j, v+i+j))
            squares[sum(edge in present for edge in face)] += 1
    if squares[4]:
        parser.error("incumbent contains a four-cycle")
    print(len(present), len(blockers))
    for row in blockers:
        print(len(row), *sum(row, []))
    summary = {
        "sha256": hashlib.sha256(raw).hexdigest(),
        "square_histogram": squares,
        "blocker_histogram": Counter(map(len, blockers)),
    }
    parser.exit(0, json.dumps(summary, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
