"""Read the instance, check graph and run exact two-loss insertions."""
from collections import Counter
from itertools import combinations
from pathlib import Path

edges = [tuple(map(int,line.split())) for line in Path('support/ports.txt').read_text().splitlines()]
assert len(edges)==82 and all(0<=a<b<41 for a,b in edges) and len(set(edges))==82

def distances(edges,n):
    adj = [set() for _ in range(n)]
    for a,b in edges:
        assert b not in adj[a] and a!=b
        adj[a].add(b)
        adj[b].add(a)
    assert all(len(a)==4 for a in adj)
    hist = Counter()
    bad = []
    for i in range(n):
        dist = {i:0}
        queue = [i]
        for v in queue:
            for w in adj[v]:
                if w not in dist:
                    dist[w] = dist[v]+1
                    queue.append(w)
        for j in range(i):
            d = dist.get(j,float('inf'))
            hist[d]+=1
            if d>3: bad.append((j,i,d))
    return dict(sorted(hist.items())), bad

if __name__=='__main__':
    hist,bad=distances(edges,41)
    assert not bad and hist[3]
    print('reference',hist)
    best = 100000
    stats = Counter()
    for e,f in combinations(edges,2):
        if len(set(e+f))!=4: continue
        upgrade = [x for x in edges if x not in (e,f)] + [(i,41) for i in e+f]
        hist,bad=distances(upgrade,42)
        stats[len(bad)] += 1
        if len(bad)<best:
            best=len(bad)
            record=(e,f,hist,bad)
    print('two losses',sum(stats.values()),'bad pair counts',dict(sorted(stats.items())))
    print('closest two loss',record)
