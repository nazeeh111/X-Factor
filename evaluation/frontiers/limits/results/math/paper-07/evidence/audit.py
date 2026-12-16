"""Independent input, endpoint and placement checks. No third-party modules."""
from collections import Counter
from pathlib import Path

primes = [p for p in range(2, 344) if all(p % j for j in range(2, p))]

def full(A):
    return [p for p in primes if len({x % p for x in A}) == p]

def read(s, n, span):
    A = list(map(int, s.split()))
    assert A == sorted(set(A)) and len(A) == n
    assert (A[0], A[-1]) == (0, span)
    assert not full(A)
    return A

P = read(Path("support/engelsma.txt").read_text(), 343, 2340)
rows = [read(s, 342, 2328)
        for s in Path("support/optimal342.txt").read_text().splitlines() if s.strip()]
assert len(set(map(tuple, rows))) == len(rows) == 16
print("primes", len(primes), "inputs checked", len(rows)+1)
for D in [2334, 2336, 2338]:
    obstructions = [full(row + [x]) for row in rows for x in (2328-D, D)]
    assert all(obstructions)
    print("D", D, "failed extensions", len(obstructions),
          "first covering primes", sorted(Counter(w[0] for w in obstructions).items()))

def positions(R, terminal):
    bad = []
    for p in primes:
        h = Counter(x % p for x in P)
        empty = set(range(p)) - h.keys()
        if len(empty) == 1 and min(h.values()) > R:
            bad.append((p, empty.pop()))
    lo, hi = P[342-R]-2338, P[R]
    pool = {x for x in range(lo, hi+2339)
            if all(x % p != a for p, a in bad)}
    assert set(P) <= pool
    print("R", R, "starts", lo, hi, "outsiders", len(pool-set(P)), "omissions", bad)
    for D in ([2334, 2336, 2338] if terminal else [2338]):
        starts = []
        for s in sorted(pool):
            if s > hi: break
            t = s+D
            win = pool & set(range(s, t+1))
            if len(win) < 343 or len(win.intersection(P)) < 343-R: continue
            if terminal:
                if t not in win: continue
                if not any(a > s and t-a > 2328 for a in win): continue
                if not any(a < t and a-s > 2328 for a in win): continue
            starts.append(s)
        print("width", D, "placements", len(starts), starts)

positions(15, False)
positions(19, True)
positions(23, True)

# Alignment check. A term in row Q maps to P by y -> a + e*y.
# For each fixed e, count (x,y) in P x Q with x-e*y=a.
for i, Q in enumerate(rows, 1):
    best = max((n, a, e) for e in [-1, 1]
               for a, n in Counter(x-e*y for x in P for y in Q).items())
    m, a, e = best
    assert m == len(set(P).intersection(a+e*y for y in Q))
    print("row", i, "best intersection", m, "a", a, "sign", e)
