"""Independent breadth-first checks, automorphisms and two-loss baseline."""
from itertools import permutations, combinations
from collections import Counter
from pathlib import Path

edges = [tuple(map(int,line.split())) for line in Path('support/ports.txt').read_text().splitlines()]
assert len(edges) == len(set(edges)) == 82 and all(0 <= a < b < 41 for a,b in edges)

def adjacency(n, edges):
    g=[set() for i in range(n)]
    for a,b in edges:
        assert a != b and a not in g[b]
        g[a].add(b)
        g[b].add(a)
    assert all(len(r)==4 for r in g)
    return g

def distances(g):
    hist = Counter()
    far = []
    for i in range(len(g)):
        d = {i:0}
        q = [i]
        for v in q:
            for w in g[v]:
                if w not in d:
                    d[w] = d[v]+1
                    q.append(w)
        for j in range(i+1,len(g)):
            l = d.get(j,len(g))
            hist[l] += 1
            if l>3:
                far.append((i,j))
    return dict(sorted(hist.items())),far

def automorphisms(g):
    n=len(g)
    # Individualize images using joint color refinement.
    def split(x,y):
        while True:
            t={}
            def refine(c):
                return [t.setdefault((c[i],tuple(sorted(c[j] for j in g[i]))),len(t)) for i in range(n)]
            a,b=refine(x),refine(y)
            if Counter(a)!=Counter(b):
                return
            if len(t)==n:
                p=tuple(b.index(e) for e in a)
                assert all(p[j] in g[p[i]] for i,j in edges)
                yield p
                return
            if len(t)==len(set(x)):
                break
            x,y=a,b
        size,color=min((v,k) for k,v in Counter(a).items() if v>1)
        a[a.index(color)]=n
        for j in range(n):
            if b[j]==color:
                z=b.copy()
                z[j]=n
                yield from split(a,z)
    yield from split([0]*n,[0]*n)

def main():
    g=adjacency(41,edges)
    hist,far=distances(g)
    assert not far
    print("old",hist)
    group=list(automorphisms(g))
    print("automorphisms",len(group))
    lookup={e:i for i,e in enumerate(edges)}
    def images(a,b):
        return {lookup[tuple(sorted((p[a],p[b])))] for p in group}
    orbits=sorted(set(tuple(sorted(images(*e))) for e in edges))
    print("edge orbits",[(o[0],len(o)) for o in orbits])
    best = 999
    for ab,cd in combinations(edges,2):
        s=ab+cd
        if len(set(s))<4:
            continue
        graph=adjacency(42,(set(edges)-{ab,cd}) | {(u,41) for u in s})
        d,f=distances(graph)
        if len(f)<best:
            best=len(f)
            witness=(ab,cd,d,f)
    print("best two-loss",best,witness)

if __name__=='__main__':
    main()
