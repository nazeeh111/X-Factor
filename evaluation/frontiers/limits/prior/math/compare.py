"""Run with Python 3.10+ and the two input text files in the current directory."""
from collections import Counter
from pathlib import Path

P = frozenset(map(int, Path("engelsma.txt").read_text().split()))
Y = [frozenset(map(int, row.split())) for row in Path("optimal342.txt").read_text().splitlines()]
primes = [p for p in range(2, 344) if all(p % j for j in range(2, p))]
assert (len(P), min(P), max(P)) == (343, 0, 2340)
assert len(set(Y)) == len(Y) == 16
assert all((len(y), min(y), max(y)) == (342, 0, 2328) for y in Y)
assert all(len({x % p for x in y}) < p for y in Y + [P] for p in primes)
assert all({2328-x for x in y} in Y for y in Y)
for y in Y:
    assert max(len(P & {x+2 for x in y}), len(P & {2330-x for x in y})) == 330
    for d in range(2330, 2340, 2):
        for z in (d, 2328-d):
            assert any(len({x % p for x in y | {z}}) == p for p in primes)

def pool(b):
    result = set(range(-2338, 4679))
    for p in primes:
        c = Counter(x % p for x in P)
        if len(c) == p - 1 and min(c.values()) > b:
            result = {x for x in result if x % p in c}
    return result

v = pool(29)
for d in (2334, 2336, 2338):
    roots = [a for a in v if a+d in v and sum(a <= x <= a+d for x in P) >= 314]
    print(d, len(roots), sum(any(a+i in v for i in range(2, d-2328, 2)) and
                             any(a+d-i in v for i in range(2, d-2328, 2)) for a in roots))
v = pool(19)
s = sorted(P)
lo, hi = s[-20]-2338, s[19]
print("R=19", sum(lo <= x <= hi for x in v), sum(lo <= x <= hi+2338 for x in v-P))

# All relevant primes and all allowed choices for the 341-point core.
must = (0, 2, 2330, 2334)
for omit in (1, 3):
    best = 343
    for row in Y:
        blocks = []
        for p in primes:
            masks = [0]*p
            for i, x in enumerate(row):
                masks[(x+2) % p] |= 1 << i
            blocked = {z % p for z in must}
            choices = [m for r, m in enumerate(masks) if r not in blocked and (p != 5 or r == omit)]
            if 0 not in choices:
                blocks.append(choices)
        blocks.sort(key=lambda b: min(map(int.bit_count, b)), reverse=True)
        def explore(index, lost):
            global best
            if lost.bit_count() >= best:
                return
            if index == len(blocks):
                best = lost.bit_count()
                return
            for u in sorted({m | lost for m in blocks[index]}, key=int.bit_count):
                explore(index + 1, u)
        explore(0, 0)
    print("core", omit, best)
