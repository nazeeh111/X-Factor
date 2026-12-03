"""Exact bounded exchange check on a square-free Boolean cube subgraph."""
from collections import defaultdict
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import perf_counter_ns


def edge_id(vertex, axis, dimension):
    return (vertex & ~(1 << axis)) * dimension + axis


def read_edges(path, dimension):
    present = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        entries = line.split()
        if len(entries) != 2 or any(not entry.isascii() or not entry.isdecimal() for entry in entries):
            raise ValueError("edge lines require two unsigned integer endpoints")
        u, v = map(int, entries)
        difference = u ^ v
        if max(u, v) >= 1 << dimension or difference.bit_count() != 1:
            raise ValueError("endpoints must be adjacent cube vertices")
        edge = edge_id(u, difference.bit_length() - 1, dimension)
        if edge in present:
            raise ValueError("duplicate edge")
        present.add(edge)
    return present


def cube(dimension):
    incident = {}
    for vertex in range(1 << dimension):
        for axis in range(dimension):
            if vertex & (1 << axis):
                continue
            across = vertex ^ (1 << axis)
            incident[edge_id(vertex, axis, dimension)] = tuple(
                (edge_id(vertex, side, dimension), edge_id(across, side, dimension),
                 edge_id(vertex ^ (1 << side), axis, dimension))
                for side in range(dimension) if axis != side
            )
    return incident


def solve(dimension, radius, present):
    incident = cube(dimension)
    groups = defaultdict(list)
    min_blockers = dimension
    for edge, others in incident.items():
        blockers = [(a, b, c) for a, b, c in others if a in present and b in present and c in present]
        if edge in present:
            if blockers:
                raise ValueError("input contains a square")
            continue
        min_blockers = min(min_blockers, len(blockers))
        if len(blockers) == radius:
            for keys in product(*blockers):
                groups[tuple(sorted(keys))].append(edge)
    if min_blockers < radius:
        raise ValueError("some absent edge has fewer blockers than the requested radius")

    counts = [0, 0]
    checked = [0, 0]
    witnesses = [None, None]
    working = bytearray((1 << dimension) * dimension)
    for edge in present:
        working[edge] = 1
    for removed, available in sorted(groups.items()):
        if len(available) < radius:
            continue
        for edge in removed:
            working[edge] = 0
        for index, added_count in enumerate((radius, radius + 1)):
            for added in combinations(available, added_count):
                checked[index] += 1
                for edge in added:
                    working[edge] = 1
                formed_square = any(working[a] and working[b] and working[c]
                                    for edge in added for a, b, c in incident[edge])
                for edge in added:
                    working[edge] = 0
                if formed_square:
                    continue
                counts[index] += 1
                if witnesses[index] is None:
                    witnesses[index] = [list(removed), list(added)]
        for edge in removed:
            working[edge] = 1
    return {
        "dimension": dimension, "radius": radius, "present_edges": len(present),
        "min_blockers": min_blockers, "deletion_patterns": len(groups),
        "checked_equal_subsets": checked[0], "checked_improving_subsets": checked[1],
        "equal_subsets": counts[0], "improving_subsets": counts[1],
        "first_equal": witnesses[0], "first_improving": witnesses[1],
    }


def main():
    dimension, radius = map(int, sys.argv[1:3])
    repetitions = int(sys.argv[4]) if len(sys.argv) == 5 else 1
    if not 2 <= dimension <= 8 or not 1 <= radius <= 3 or repetitions < 1:
        raise ValueError("require dimension 2–8, radius 1–3, and positive repetitions")
    present = read_edges(Path(sys.argv[3]), dimension)
    timings = []
    for _ in range(repetitions):
        started = perf_counter_ns()
        result = solve(dimension, radius, present)
        timings.append((perf_counter_ns() - started) / 1e6)
    print(json.dumps({"result": result, "solve_ms": timings}))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
