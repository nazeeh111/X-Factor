"""Independent count of terminal patterns before the main search at K=20."""
from collections import Counter
P=set(map(int,open('support/engelsma.txt').read().split()))
K=20
primes=[p for p in range(2,140) if all(p%i for i in range(2,p))]
bounds={}
for p in primes:
    counts=Counter(x%p for x in P)
    bounds[p]=[r for r in range(p) if counts[r]<=K]
forced={p:v[0] for p,v in bounds.items() if len(v)==1}
assert set(forced)=={2,3,5,7,11,13}
lo,hi=sorted(P)[-K-1]-2338,sorted(P)[K]
for h,expected in zip((2334,2336,2338),(6,16,12)):
    count=0
    remaining=[]
    for a in range(lo,hi+1,2):
        b=a+h
        for f in range(2,h-2329,2):
            for g in range(2,h-2329,2):
                F={a,a+f,b-g,b}
                if any(x%p==v for p,v in forced.items() for x in F):continue
                inside={x for x in P if x in F or a+f<=x<=b-g}
                cost=len(P-inside)
                if cost>K:continue
                count+=1
                for p in primes:
                    counts=Counter(x%p for x in inside)
                    choices=set(range(p))-{x%p for x in F}
                    if not choices or cost+min(counts[r] for r in choices)>K:break
                else:
                    remaining.append((a,f,g))
    assert count==expected
    print(h,count,remaining)
