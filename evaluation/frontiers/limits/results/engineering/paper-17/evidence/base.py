"""Independent breadth first verifier and automorphism count for the supplied input."""
from collections import Counter
from itertools import combinations

def distances(a):
    ans = Counter()
    fail = []
    for s in range(len(a)):
        todo, d = [s], {s:0}
        for u in todo:
            for v in a[u]:
                if v not in d:
                    d[v] = d[u]+1
                    todo.append(v)
        assert len(d) == len(a)
        for u in range(s):
            ans[d[u]] += 1
            if d[u] > 3: fail.append((u, s))
    return ans, fail

def input_edges():
    return [tuple(map(int,line.split())) for line in open('support/ports.txt') if line.strip()]

def graph(n,edges):
    a = [set() for i in range(n)]
    for x,y in edges:
        assert 0<=x<y<n and y not in a[x]
        a[x].add(y)
        a[y].add(x)
    assert all(len(r) == 4 for r in a)
    return a

def automorphisms(a):
    n = len(a)
    color = [0]*n
    for _ in range(n):
        # color by distances and closed walks of length 3,4,5
        tab = {}
        c = []
        for x in range(n):
            w = [int(i==x) for i in range(n)]
            count = []
            for k in range(6):
                w = [sum(w[j] for j in a[i]) for i in range(n)]
                count.append(w[x])
            key = tuple(count),color[x],tuple(sorted(color[i] for i in a[x]))
            c.append(tab.setdefault(key,len(tab)))
        if c==color: break
        color=c
    print('color classes',Counter(color))
    def extend(p):
        if len(p)==n:
            yield [p[i] for i in range(n)]
            return
        avail = set(range(n))-set(p.values())
        x = min(set(range(n))-set(p), key=lambda i: (-len(a[i]&p.keys()), color.count(color[i])))
        for y in sorted(avail):
            if color[x]==color[y] and all((i in a[x])==(p[i] in a[y]) for i in p):
                p[x]=y
                yield from extend(p)
                del p[x]
    yield from extend({})

if __name__=='__main__':
    a = graph(41,input_edges())
    print('base',distances(a))
    aut = list(automorphisms(a))
    print(len(aut),'automorphisms')
    for p in aut[:6]: print(*p)
    from math import comb
    p=aut[1]
    edges = input_edges()
    fixed = [e for e in edges if tuple(sorted(map(p.__getitem__,e)))==e]
    print('fixed edges',fixed)
    f=len(fixed)
    for k in range(2,9):
        allsets=comb(82,k)
        invariant=sum(comb(f,k-2*j)*comb((82-f)//2,j) for j in range(k//2+1))
        print(k,allsets,invariant,(allsets+invariant)//2)
    # At k=2 the new vertex fills all four different slots.
    counts=Counter()
    best=10000
    for x,y in combinations(edges,2):
        if len(set(x+y))<4: continue
        g=graph(42, (set(edges)-{x,y})|{(u,41) for u in x+y})
        hist,far=distances(g)
        counts[len(far)]+=1
        if len(far)<best:
            best=len(far)
            first=(x,y,hist,far)
    print('two-loss cases by missing pair count',sorted(counts.items()))
    print('first best',first)
