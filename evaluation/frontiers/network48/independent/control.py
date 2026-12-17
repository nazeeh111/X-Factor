"""Check the relaxed configuration printed by ./certify --relax. Python 3.10+."""
import sys
from collections import Counter

if not __debug__:
    raise RuntimeError("Run without -O")
lines = sys.stdin.read().splitlines()
tokens = lines[lines.index("relaxed partial neighborhood") + 1].split()
assert len(tokens) == 48
vertices = set(range(48))
g = [{u for u in vertices if int(mask) >> u & 1} for mask in tokens]
for v in vertices:
    assert v not in g[v] and all(v in g[u] for u in g[v])
    assert len(g[v]) == 4 if v < 8 or 26 <= v < 33 else 2 <= len(g[v]) <= 4

# Count nonbacktracking paths by direct traversal, independently of the C++ masks.
miss = []
for v in range(48):
    walks = [(v,)]
    near = set()
    for depth in range(4):
        endpoints = Counter(w[-1] for w in walks)
        assert not (near & endpoints.keys())
        assert max(endpoints.values(), default=0) <= (2 if depth == 3 else 1)
        if depth == 3:
            assert sum(n - 1 for n in endpoints.values()) <= 5
        near.update(endpoints)
        walks = [p + (u,) for p in walks for u in g[p[-1]]
                 if len(p) == 1 or u != p[-2]]
    if v == 26:
        assert near == vertices
        assert endpoints[0] == endpoints[1] == 2
    if v in g[26]:
        assert ({5,6,7} if v < 17 else {2,3,4}) <= near
    if v in (set(range(8,26)) - {14,23}) and len(g[v]) == 4:
        assert ({5,6,7} if v < 17 else {2,3,4}) <= near
    if 27 <= v < 48 and len(g[v]) == 4:
        assert set(range(2,8)) <= near
    if v in g[26]:
        miss.extend((v, t) for t in sorted(set(range(8,26)) - near))
assert miss
print("Relaxed assignment passes the degree, girth, distance-from-x and three-path checks.")
print("Primary-to-leaf distances exceeding three", miss)
