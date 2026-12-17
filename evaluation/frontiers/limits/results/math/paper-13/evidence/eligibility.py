# Separate endpoint accounting without mutable sieve state.
from inputs import P, primes
import sys
B=int(sys.argv[1])
assert 0<=B<100
F=set(P)
covered={}
for p in primes(343)[1:]:
    occ=[sum(x%p==r for x in P) for r in range(p)]
    m=min(t for t in occ if t)
    print('p,min_positive,holes',p,m,occ.count(0))
    if m<=B or occ.count(0)!=1: break
    covered[p]=occ.index(0)
# Original coordinates. Even endpoints, within 2338 of a retained term.
# Sweep all even offsets including ones rejected by the individual tails.
tried=0
for D in (2334,2336,2338):
    starts=[]
    for L in range(-2338,2341,2):
        R=L+D
        if L>P[B] or R<P[342-B]:continue
        if L>=P[342-B]-2338:tried+=1
        if any(L%p==r or R%p==r for p,r in covered.items()): continue
        if sum(L<=v<=R for v in P)<343-B:continue
        if sum(all(v%p!=r for p,r in covered.items()) for v in range(L,R+1,2))<343:continue
        starts.append(L//2)
    print('D, number, halved starts',D,len(starts),starts)
print('joint envelope pairs',3*((P[B]-(P[342-B]-2338))//2+1))
