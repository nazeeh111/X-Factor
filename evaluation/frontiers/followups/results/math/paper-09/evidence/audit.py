"""Read check.cpp's 'audit' stream. Recount each tuple by sums of left elements."""
import sys
from collections import Counter


def outcomes(m, a, b, last, first=0):
    if not 1 < m < a < b < last:
        return
    # Include every combination, allowing repeated values and taking a set.
    pool = {x + y + z for x in range(0, last, m)
            for y in range(0, last - x, a)
            for z in range(0, last - x - y, b)}
    for c in range(max(first, b + 1), last + 1):
        if c - 1 in pool:
            continue
        pos = [v for v in pool if 0 < v < c]
        pairs = {x + y for x in pos for y in pos}
        if set(pos) - pairs != {m, a, b}:
            continue
        L = len(pos) + 1
        D = len(pairs & set(range(c, c + m)))
        q = (c + m - 1) // m
        yield m, a, b, c, L, D, 3 * L - q * D + q * m - c


def expect():
    for m in range(1, 81):
        for a in range(m + 1, m + 7):
            for b in range(a + 1, 80):
                yield from outcomes(m, a, b, 80)
    yield from outcomes(19, 26, 27, 90, 77)


def one(m, a, b, c):
    return next(outcomes(m, a, b, c, c), None)


def check_witnesses(filename):
    regions = {(d, "small") for d in range(2, 7)} | {(d, "large") for d in range(3, 7)}
    with open(filename) as results:
        for line in results:
            if line.strip() == "No negative E in the candidate regions.":
                continue
            fields = line.split()
            gap, region = int(fields[0]), fields[1]
            regions.remove((gap, region))
            m, a, b, c, L, D = map(int, fields[-6:])
            E = int(fields[fields.index("min") + 1])
            q = 1 + (c - 1) // m
            if (a - m != gap or ((m <= q * gap) != (region == "small"))
                    or one(m, a, b, c) != (m, a, b, c, L, D, E)):
                raise SystemExit(f"Incorrect witness {line}")
    if regions:
        raise SystemExit(f"Missing regions {regions}")
    print("All nine reported minima have matching direct witnesses.")


def main(lines):
    for bad in ((5, 10, 11, 15), (5, 6, 11, 15), (5, 6, 7, 11), (4, 5, 7, 7)):
        assert one(*bad) is None
    print("noncoprime control", one(6, 8, 10, 14))
    assert one(6, 8, 10, 14) is not None
    assert one(19, 26, 27, 90)[4:] == (23, 15, -1)
    assert one(51, 56, 58, 412)[4:] == (120, 41, 38)
    for d in range(1, 7):
        assert one(224, 224 + d, 288, 1120)[4:] == (34, 19, 7)
    counts = Counter()
    conductors = set()
    for ref in expect():
        other = tuple(map(int, next(lines, "").split()))
        if other != ref:
            raise SystemExit(f"Mismatch. Expected {ref}, received {other}")
        counts[ref[1] - ref[0]] += 1
        if ref[1] - ref[0] <= 6:
            conductors.add(ref[3])
    if next(lines, None) is not None:
        raise SystemExit("Unexpected further record")
    print("by gap", sorted(counts.items()))
    print("all gaps 1 through 6", sum(counts[d] for d in range(1, 7)))
    print("unattained c within 1..80", sorted(set(range(1, 81)) - conductors))
    print("All records match.")


if __name__ == "__main__":
    main(sys.stdin)
    if len(sys.argv) == 2:
        check_witnesses(sys.argv[1])
