from collections import Counter
from itertools import combinations
from pathlib import Path
import sys
def load(path, n):
    nb = [set() for _ in range(n)]
    for line in Path(path).read_text().splitlines():
        u, v = map(int,line.split())
        assert 0 <= u < v < n and v not in nb[u]
        nb[u].add(v)
        nb[v].add(u)
    assert all(len(s) == 4 for s in nb)
    return nb
def profile(nb):
    hist = Counter()
    missing = []
    for x in range(len(nb)):
        seen = {x}
        boundary = {x}
        d = 0
        while boundary:
            for y in boundary:
                if y > x:
                    hist[d] += 1
                    if d > 3:
                        missing.append((x,y))
            boundary = set().union(*(nb[z] for z in boundary)) - seen
            seen.update(boundary)
            d += 1
        assert len(seen) == len(nb)
    return sorted(hist.items()), sorted(missing)
def refine(nb):
    color = [0]*len(nb)
    while True:
        sig = []
        for i,s in enumerate(nb):
            d = Counter(j for k in s for j in nb[k] if j != i)
            sig.append((color[i],tuple(sorted(color[k] for k in s)),len(s & set(d)),tuple(sorted(d.values()))))
        ranks = {k:v for v,k in enumerate(sorted(set(sig)))}
        new = [ranks[k] for k in sig]
        if new == color:
            return Counter(new)
        color = new
if __name__ == '__main__':
    nb = load('support/ports.txt',41)
    print('base', profile(nb))
    print('class sizes',sorted(refine(nb).values()))
    uniq = {}
    for u,s in enumerate(nb):
        for v in s:
            if u>=v: continue
            uniq[u,v]=[]
            for a in s-{v}:
                for b in nb[v]-{u}:
                    if a==b or b in nb[a] or nb[a] & nb[b]: continue
                    if sum(len(nb[c]&nb[b]) for c in nb[a])==1: uniq[u,v].append((a,b))
    print('unique-middle pairs per deleted edge',sorted(Counter(map(len,uniq.values())).items()))
    if len(sys.argv) > 1:
        new = load(sys.argv[1],42)
        print('upgrade',profile(new))
        lost = [(a,b) for a,s in enumerate(nb) for b in sorted(s-new[a]) if a<b]
        print('losses',len(lost), lost)
