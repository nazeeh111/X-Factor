"""Simple, independent BFS checks of the reference and optional edited graphs."""
from collections import Counter, deque

def links():
    e=[tuple(map(int, row.split())) for row in open('support/ports.txt')]
    assert len(e)==len(set(e))==82 and all(0<=u<v<41 for u,v in e)
    return e

def distances(n, edges):
    a=[set() for _ in range(n)]
    for u,v in edges:
        assert 0<=u<n and 0<=v<n and u!=v and v not in a[u]
        a[u].add(v)
        a[v].add(u)
    assert all(len(row)==4 for row in a)
    d=Counter()
    for s in range(n):
        q=deque([s])
        dist={s:0}
        while q:
            u=q.popleft()
            for v in a[u]:
                if v not in dist:
                    dist[v]=dist[u]+1
                    q.append(v)
        assert len(dist)==n
        d.update(dist[t] for t in range(s+1,n))
    return dict(sorted(d.items()))

if __name__=='__main__':
    e=links()
    print("Reference", distances(41,e))
    from itertools import combinations
    counts=Counter()
    best=10**9
    for cut in combinations(e,2):
        ends={x for edge in cut for x in edge}
        if len(ends)<4:
            continue
        add=[(x,41) for x in sorted(ends)]
        stats=distances(42,(set(e)-set(cut)).union(add))
        missed=sum(y for x,y in stats.items() if x>3)
        counts[missed]+=1
        if missed < best:
            best=missed
            example=(cut,add,stats)
    print('Two losses',sum(counts.values()),'minimum misses',best,'attained',counts[best])
    print('Example',example)
