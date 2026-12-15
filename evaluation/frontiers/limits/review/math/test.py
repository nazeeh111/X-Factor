"""Reconstruct Sutherland's 16 rows and check every single-end extension.
Run from the task root with python3 -B output/test.py (standard library only).

The congruences are derived from the union of the eight rows starting 0, 6, 8
at https://math.mit.edu/~drew/sequences_342_2328.txt. No network is used.
"""
from collections import Counter
from itertools import combinations
from math import isqrt

primes = [p for p in range(2, 344) if all(p % d for d in range(2, isqrt(p) + 1))]
omit = [(2, 1), (3, 1), (5, 4), (7, 3), (11, 4), (13, 12), (17, 14),
        (19, 16), (23, 19), (29, 22), (31, 15), (37, 7), (41, 2),
        (43, 18), (47, 3), (53, 45), (59, 17), (61, 12), (67, 25),
        (71, 52), (73, 63), (79, 27), (83, 72), (113, 70)]
universe = frozenset(x for x in range(2329) if all(x % p != r for p, r in omit))
assert len(universe) == 344

def covered(s):
    return tuple(p for p in primes if len({x % p for x in s}) == p)

# When removing only two points, a newly empty class can have size at most two.
assert covered(universe) == (97, 101)
columns = [[frozenset(x for x in universe if x % p == r) for r in range(p)]
           for p in covered(universe)]
usable = [[c for c in classes if len(c) <= 2] for classes in columns]
rows = set()
for pair in combinations(sorted(universe - {0, 2328}), 2):
    deleted = frozenset(pair)
    if all(any(c <= deleted for c in classes) for classes in usable):
        row = universe - deleted
        rows.add(row)
        rows.add(frozenset(2328 - x for x in row))
assert len(rows) == 16
for row in rows:
    assert len(row) == 342 and min(row) == 0 and max(row) == 2328
    assert not covered(row) and {0, 6, 2322, 2328} <= row
print('Distinct admissible rows of diameter 2328', len(rows))
for d in range(2330, 2340, 2):
    bad = Counter(covered(row | {d}) for row in rows)
    assert () not in bad
    print(d, sorted(bad.items()))
from pathlib import Path
from hashlib import sha256
table = Path(__file__).with_name('sequences_342_2328.txt').read_bytes()
entries = [list(map(int, line.split())) for line in table.splitlines()]
assert len(entries) == 16
assert all(line == sorted(set(line)) and len(line) == 342 for line in entries)
assert {frozenset(row) for row in entries} == rows
print('All 16 reconstructed rows exactly match the normalized public data')
print('SHA256', sha256(table).hexdigest())
