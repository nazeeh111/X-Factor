from collections import Counter, deque
def distances(n, edges):
    N=[set() for _ in range(n)]
    for u,v in edges:
        assert u in range(n) and v in range(n) and u!=v and u not in N[v]
        N[u].add(v);N[v].add(u)
    tally=Counter()
    for i in range(n):
        q=deque([i]); d={i:0}
        while q:
            a=q.popleft()
            for b in N[a]:
                if b not in d:
                    d[b]=d[a]+1
                    q.append(b)
        assert len(d)==n
        tally.update(d[j] for j in range(i))
    return N, tally
E=[tuple(map(int,l.split())) for l in open("support/ports.txt")]
if __name__=="__main__":
    N,H=distances(41,E)
    assert all(len(r)==4 for r in N) and max(H)==3
    print("reference",len(E),"edges",dict(sorted(H.items())))
    best=10000
    for i,(u,v) in enumerate(E):
        for j,(x,y) in enumerate(E[:i]):
            if len({x,y,u,v})!=4: continue
            L=[e for k,e in enumerate(E) if k not in [i,j]]+[(a,41) for a in [x,y,u,v]]
            _,h=distances(42,L)
            score=sum(w for k,w in h.items() if k>3)
            if score<best:
                best=score
                result=(E[i],E[j],dict(sorted(h.items())))
    print("two-loss best (deletions, unordered distances)",best,result)
