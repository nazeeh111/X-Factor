import json
from collections import Counter
from itertools import combinations

SIZE = 16
TARGETS = {"A": (2, 3, 2, 2, 2, 1, 2, 1), "B": (4, 3, 2, 2, 1, 1, 1, 1)}
PATTERNS = {"P": (0, 1), "Q": (0, 1, 8), "R": (0, 1, 2),
            "S": (0, 1, 4), "T": (0, 2, 4)}


def images(points):
    return {tuple(sorted((sign * x + offset) % SIZE for x in points))
            for sign in (1, -1) for offset in range(SIZE)}


def histogram(points):
    counts = [0] * 8
    for left, right in combinations(points, 2):
        d = right - left
        counts[min(d, SIZE - d) - 1] += 1
    return tuple(counts)


def read_mode(points, pattern):
    return sum(set(image).issubset(points) for image in images(pattern))


def solve():
    classes = {name: set() for name in TARGETS}
    names = {hist: name for name, hist in TARGETS.items()}
    for points in combinations(range(SIZE), 6):
        name = names.get(histogram(points))
        if name:
            classes[name].add(min(images(points)))

    results = {}
    for name, group in classes.items():
        reps = sorted(group)
        mode, counts = None, []
        if len(reps) > 1:
            readings = {m: [read_mode(rep, p) for rep in reps]
                        for m, p in PATTERNS.items()}
            mode = min(PATTERNS, key=lambda m: max(Counter(readings[m]).values()))
            counts = readings[mode]
        results[name] = dict(classes=reps, mode=mode, counts=counts)
    return results


if __name__ == "__main__":
    print(json.dumps(solve(), indent=2))
