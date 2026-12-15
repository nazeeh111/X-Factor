"""Run from the engineering directory. No downloads or third-party packages."""
from collections import Counter, deque
from hashlib import sha256
from itertools import combinations
from pathlib import Path

# Leaps in Bounds, degree-diameter-4-3-lower-41.s6, accessed 2026-12-15
# See review.md for the file and sparse6 format references.
s6 = ':ha?_[_ADBpg?eWDBPpS{NL`Ap{CGE``wWkWO_ay[cbGJo@{?ST_p`o{lJFSbKGIULPRhyGLMo`p?v?@bbCoqZidhHKu_gEBqUm`QH^'
assert s6[0] == ':' and ord(s6[1])-63 == 41
bits = ''.join(f'{ord(c)-63:06b}' for c in s6[2:])
v, decoded = 0, []
for i in range(0,len(bits)-6,7):
    v += int(bits[i])
    x = int(bits[i+1:i+7],2)
    if x > v:
        v = x
    else:
        decoded.append((x,v))
raw = Path('ports.txt').read_bytes()
print('ports.txt sha256',sha256(raw).hexdigest())
links = [tuple(map(int,row.split())) for row in raw.splitlines()]
assert links == decoded and len(set(links)) == len(links) == 82
print('sparse6 matches, including ordering',len(links))
N = [set() for _ in range(41)]
for u,v in links:
    assert 0 <= u < v < 41
    N[u].add(v)
    N[v].add(u)
assert all(len(row)==4 for row in N)

def bfs(a):
    dist = {a:0}
    q = deque([a])
    while q:
        u = q.popleft()
        for v in N[u]:
            if v not in dist:
                dist[v] = dist[u]+1
                q.append(v)
    assert len(dist)==41
    return dist

D = [bfs(a) for a in range(41)]
assert all(max(row.values())==3 for row in D)
print('degree 4, diameter 3, unordered distance counts',
      sorted(Counter(D[u][v] for u,v in combinations(range(41),2)).items()))
print('triangles',sum(len(N[u] & N[v]) for u,v in links)//3)
sq = sum(len(list(combinations(N[u]&N[v],2))) for u,v in combinations(range(41),2))//2
print('squares',sq)
balls = [sum(1<<u for u,d in row.items() if d<=2) for row in D]
hist = Counter((a|b|c|d).bit_count() for a,b,c,d in combinations(balls,4))
print('four original radius-2 balls, union-size histogram',sorted(hist.items()))
