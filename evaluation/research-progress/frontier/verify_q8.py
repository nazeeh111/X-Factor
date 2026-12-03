#!/usr/bin/env python3
"""Check an unrestricted edge-list certificate for the eight-dimensional cube."""

import argparse
import json
import sys
from itertools import combinations
from pathlib import Path


DIMENSION = 8
VERTICES = 1 << DIMENSION


class InvalidEdges(ValueError):
    """The candidate does not specify a simple subgraph of the cube."""


def read_edges(path):
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, dict):
        return payload.get("edges")
    return payload


def check(records):
    if not isinstance(records, list):
        raise InvalidEdges("expected an edge list")

    edges = set()
    neighbors = [set() for _ in range(VERTICES)]
    for index, edge in enumerate(records):
        if (
            not isinstance(edge, list)
            or len(edge) != 2
            or any(type(vertex) is not int or not 0 <= vertex < VERTICES for vertex in edge)
        ):
            raise InvalidEdges(f"edge {index} must have two integer endpoints in 0..255")
        u, v = sorted(edge)
        difference = u ^ v
        if difference.bit_count() != 1:
            raise InvalidEdges(f"{u},{v} is not a cube edge")
        if (u, v) in edges:
            raise InvalidEdges(f"{u},{v} is duplicated")
        edges.add((u, v))
        neighbors[u].add(v)
        neighbors[v].add(u)

    # Every square has exactly one opposite pair on the even-parity side.
    square_count = 0
    first_square = None
    for u in range(VERTICES):
        if u.bit_count() % 2:
            continue
        for a, b in combinations(range(DIMENSION), 2):
            v = u ^ (1 << a) ^ (1 << b)
            if u >= v:
                continue
            common = neighbors[u] & neighbors[v]
            if len(common) == 2:
                square_count += 1
                if first_square is None:
                    x, y = sorted(common)
                    first_square = [u, x, v, y]

    return {
        "edge_count": len(edges),
        "four_cycle_count": square_count,
        "first_four_cycle": first_square,
        "valid": square_count == 0,
    }


def self_test():
    incumbent = read_edges(Path(__file__).with_name("q8-incumbent.json"))
    whole_cube = [
        [u, u ^ (1 << coordinate)]
        for u in range(VERTICES)
        for coordinate in range(DIMENSION)
        if not u & (1 << coordinate)
    ]
    incumbent_keys = {tuple(sorted(edge)) for edge in incumbent}
    added_edge = next(edge for edge in whole_cube if tuple(edge) not in incumbent_keys)
    addition = check(incumbent + [added_edge])
    outcomes = {
        "incumbent": check(incumbent) == {
            "edge_count": 682,
            "four_cycle_count": 0,
            "first_four_cycle": None,
            "valid": True,
        },
        "one_edge_addition": (
            addition["edge_count"] == 683
            and addition["four_cycle_count"] >= 1
            and not addition["valid"]
        ),
        "whole_cube": check(whole_cube)["four_cycle_count"] == 1792,
    }
    malformed = {
        "duplicate_reversed": incumbent + [incumbent[0][::-1]],
        "nonedge": [[0, 3]],
        "loop": [[3, 3]],
        "out_of_range": [[0, 256]],
        "boolean_endpoint": [[False, 1]],
    }
    for label, records in malformed.items():
        try:
            check(records)
        except InvalidEdges:
            outcomes[label] = True
        else:
            outcomes[label] = False
    print(json.dumps(outcomes, sort_keys=True))
    return 0 if all(outcomes.values()) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    operation = parser.add_mutually_exclusive_group(required=True)
    operation.add_argument("--self-test", action="store_true")
    operation.add_argument("--candidate", type=Path)
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    try:
        result = check(read_edges(args.candidate))
    except (OSError, ValueError) as error:
        print(json.dumps({"error": str(error), "valid": False}), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
