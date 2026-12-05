"""Recover the masks and independently cross-check the enumeration using cyclic gaps."""
from collections import Counter
from itertools import accumulate, combinations
import json

N = 16
TARGETS = {"A": (2, 3, 2, 2, 2, 1, 2, 1), "B": (4, 3, 2, 2, 1, 1, 1, 1)}
MODES = {"P": (0, 1), "Q": (0, 1, 8), "R": (0, 1, 2),
         "S": (0, 1, 4), "T": (0, 2, 4)}


def images(points):
    return {tuple(sorted((s * x + j) % N for x in points))
            for s in (1, -1) for j in range(N)}


def signature(points):
    hist = [0] * 8
    for x, y in combinations(points, 2):
        d = y - x
        hist[min(d, N - d) - 1] += 1
    return tuple(hist)


def count_from_gaps():
    """An anchored traversal sees every orbit. Equivalent gaps differ by a
    cyclic shift or reversal. Count forward paths, halving antipodal pairs."""
    found = {name: set() for name in TARGETS}
    for cuts in combinations(range(1, N), 5):
        bounds = (0,) + cuts + (N,)
        gaps = tuple(b - a for a, b in zip(bounds, bounds[1:]))
        variants = [g[i:] + g[:i] for g in (gaps, gaps[::-1]) for i in range(6)]
        if gaps != min(variants):
            continue
        hist = Counter(d for i in range(6)
                       for d in accumulate((gaps[i:] + gaps[:i])[:-1]))
        sig = tuple(hist[d] if d < 8 else hist[d] // 2 for d in range(1, 9))
        for name, target in TARGETS.items():
            if sig == target:
                paths = [tuple(accumulate((0,) + g[:-1])) for g in variants]
                found[name].add(min(paths))
    return found


def solve():
    classes = {key: set() for key in TARGETS}
    for points in combinations(range(N), 6):
        sig = signature(points)
        for key, target in TARGETS.items():
            if sig == target:
                classes[key].add(min(images(points)))
    assert classes == count_from_gaps()
    result = {}
    for key, reps in classes.items():
        ordered = sorted(reps)
        assert ordered
        best_mode, best_counts = None, []
        if len(ordered) > 1:
            best = len(ordered) + 1
            for mode, pattern in MODES.items():
                patterns = images(pattern)
                counts = [sum(p in patterns for p in combinations(rep, len(pattern)))
                          for rep in ordered]
                # Independent count using cyclic gaps of the unordered subsets.
                def shape(p):
                    return min(tuple((p[(i + s * (j + 1)) % len(p)]
                                      - p[(i + s * j) % len(p)]) * s % N
                                     for j in range(len(p)))
                               for i in range(len(p)) for s in (1, -1))
                check = [sum(shape(p) == shape(pattern)
                             for p in combinations(rep, len(pattern))) for rep in ordered]
                assert counts == check
                worst = max(Counter(counts).values())
                if worst < best:
                    best, best_mode, best_counts = worst, mode, counts
        result[key] = dict(classes=ordered, mode=best_mode, counts=best_counts)
    return result


if __name__ == "__main__":
    print(json.dumps(solve(), indent=2))
