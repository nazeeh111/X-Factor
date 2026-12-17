"""Direct checks independent of every submission. Simple integer sets of bits."""
from collections import Counter
from itertools import combinations
from math import comb

def require(p,s):
    if not p:raise ValueError(s)

def members(mask):
    while mask:
        q=mask&-mask
        yield q.bit_length()-1
        mask-=q

def adjacency(edges,n,regular=True):
    g=[0]*n
    for a,b in edges:
        require(0<=a<b<n and not(g[a]>>b&1),'bad input link')
        g[a]|=1<<b
        g[b]|=1<<a
    require(not regular or all(t.bit_count()==4 for t in g),'degree')
    return g

def measure(g):
    counts=Counter()
    far=[]
    for a,neighborhood in enumerate(g):
        left=(1<<a)-1
        second=0
        for t in members(neighborhood):second|=g[t]
        counts[1]+=(left&neighborhood).bit_count()
        left&=~neighborhood
        counts[2]+=(left&second).bit_count()
        left&=~second
        third=0
        for t in members(second):third|=g[t]
        counts[3]+=(left&third).bit_count()
        left&=~third
        far.extend((b,a) for b in members(left))
        d=4
        while left:
            old=third
            for t in members(old):third|=g[t]
            require(third!=old,'disconnected')
            counts[d]+=(left&third).bit_count()
            left&=~third
            d+=1
    return [counts[i] for i in range(1,max(counts)+1)],sorted(far)

def automorphisms(g):
    # Pair signature by numbers of walks of lengths 1..6.
    n=len(g)
    walks=[[int(i==j) for i in range(n)] for j in range(n)]
    sig=[[() for j in range(n)] for i in range(n)]
    for _ in range(6):
        walks=[[sum(walks[k][j] for k in members(g[i])) for j in range(n)] for i in range(n)]
        for i in range(n):
            for j in range(n):sig[i][j]+=(walks[i][j],)
    classes=[sorted(s) for s in sig]
    candidate=[[v for v in range(n) if classes[v]==classes[u]] for u in range(n)]
    order=sorted(range(n),key=lambda x:len(candidate[x]))
    def extend(mapping):
        if len(mapping)==n:
            yield tuple(mapping[i] for i in range(n))
            return
        u=order[len(mapping)]
        for v in candidate[u]:
            if v in mapping.values():continue
            if all(sig[u][i]==sig[v][j] for i,j in mapping.items()):
                yield from extend({**mapping,u:v})
    return list(extend({}))

def check(ports):
    edges=[tuple(map(int,line.split())) for line in ports.decode('ascii').splitlines()]
    require(len(edges)==82,'link count')
    g=adjacency(edges,41)
    profile,far=measure(g)
    require(profile==[82,243,495] and not far,'reference distances')
    group=automorphisms(g)
    require(len(group)==2,'reference automorphisms')
    involution=next(p for p in group if p!=tuple(range(41)))
    fixed=[e for e in edges if tuple(sorted(involution[u] for u in e))==e]
    require(len(fixed)==6 and all(involution[involution[i]]==i for i in range(41)),'fixed links')
    reps=[]
    for k in range(2,7):
        inv=sum(comb(38,a)*comb(6,k-2*a) for a in range(1+k//2))
        reps.append((comb(82,k)+inv)//2)
    require(reps==[1687,44404,875174,13645160,175090682],'orbit totals')
    print('reference',profile,'group',len(group),'fixed',fixed,'orbits',reps)
    gone=Counter()
    middle=Counter()
    for e in edges:
        _,missing=measure(adjacency(set(edges)-{e},41,False))
        gone[len(missing)]+=1
        middle[sum(not set(e).intersection(pair) for pair in missing)]+=1
    require((min(gone),max(gone))==(10,29),'damage extrema')
    require(middle=={2:5,3:32,4:28,5:4,6:12,8:1},'middle damage')
    print('single',sorted(gone.items()),'internal',sorted(middle.items()))
    hist=Counter()
    optimum=9999
    for e,f in combinations(edges,2):
        if len(set(e+f))<4: continue
        profile,far=measure(adjacency((set(edges)-{e,f})|{(a,41) for a in e+f},42))
        hist[len(far)]+=1
        if len(far)<optimum:
            optimum=len(far)
            best=e,f,profile,far
    require(sum(hist.values())==3075 and optimum==6 and hist[6]==1,'two-loss optimum')
    require(best==((6,12),(16,20),[84,246,525,6],[(0,41),(10,12),(10,20),(12,14),(20,30),(26,41)]),'two-loss witness')
    print('double',sum(hist.values()),'unique',best)
    print('histogram',sorted(hist.items()))
    pack=lambda i:i-int(i>26)
    base={(pack(i),pack(j)) for i,j in edges if 26 not in (i,j)}|{(0,21),(10,30)}
    require(measure(adjacency(base,40))==([80,240,460],[]),'control graph')
