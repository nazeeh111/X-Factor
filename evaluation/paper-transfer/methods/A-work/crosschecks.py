"""Reviewer cross-checks of selected auxiliary statements in the reports."""
import itertools
import json
import math
import pathlib
import resource
import time

start = time.process_time()
resource.setrlimit(resource.RLIMIT_CPU, (25, 30))
settings = json.loads(pathlib.Path(".validation/paper-readers/A/input.json").read_text(encoding="utf-8"))
G = settings["max_genus"]
assert settings["min_slack"] == 0

# With one or two left primitives, take all progressions ja + im below 2G.
# For every admitted omitted integer F larger than the generators the count of
# omitted numbers through F is F+1 minus the count of terms strictly below F.
counts = [G, 0, 0]
for m in range(2, G + 2):
    for a in [None] + [x for x in range(m + 1, 2 * G) if x % m]:
        starts = [0] if a is None else range(0, 2 * G, a)
        members = {x for base in starts for x in range(base, 2 * G, m)}
        for F in range(1 + (a or m), 2 * G):
            if F not in members and F + 1 - sum(n < F for n in members) <= G:
                counts[1 + int(a is not None)] += 1
print("0, 1, 2 left primitives", counts, "total", sum(counts))

# At depth two choose the three nonzero elements of L directly, with no
# generators or residue search. Count common-divisor cases by exact divisibility.
n2 = u2 = tie2 = 0
first = None
for c in range(2, G + 5):
    for positive in itertools.combinations(range((c + 1) // 2, c - 1), 3):
        n2 += 1
        m, a, b = positive
        u2 += any(a % j == b % j == m % j == 0 for j in range(2, m + 1))
        sums = {x + y for x in positive for y in positive if x + y < c + m}
        score = 12 + (2 * m - c) - 2 * len(sums)
        assert score >= 0
        if score == 0:
            tie2 += 1
            key = positive + (c,)
            first = key if first is None else min(first, key)
print("q=2 N, U, E=0, first tuple", n2, u2, tie2, first)

# Check the proposed family by integer comparisons and full linear combination
# expansion. Include coefficients giving the extra block [4m,5m).
for m in range(4, (G + 13) // 4 + 1):
    for a, b in itertools.combinations(range(m + 1, 2 * m), 2):
        if 2 * a <= 3 * m or 3 * b >= 5 * m or 3 * a == 3 * m + b:
            continue
        H = {m * i + a * j + b * k for i, j, k in itertools.product(range(5), repeat=3)}
        left = sorted(x for x in H if x < 4 * m)
        band = sorted(x for x in H if 4 * m <= x < 5 * m)
        assert len(left) == 13 and 4 * m - 1 not in left and len(band) == 10
        assert set(band) == {x + y for x in left for y in left if 4 * m <= x + y < 5 * m}
        print("Family triple", (m, a, b), "left", left, "decomposables", band)
print("Reviewer's process CPU seconds", round(time.process_time() - start, 3))
