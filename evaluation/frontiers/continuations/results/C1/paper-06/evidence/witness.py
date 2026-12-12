import sys
sys.path.insert(0,'support/frontiers/cube')
from boundary import A, cube, adjacent, counts, forest, combinations
from functools import lru_cache
@lru_cache(None)
def best(mask,n):
    Q={x for x in range(2**n) if mask>>x&1}
    if forest(Q,n):
        return sum(counts(Q,n))
    return max(best(mask^(1<<x),n) for x in Q)
def profile(D,S):
    faces={}
    for x in cube-D:
        y=sum(((x>>j)&1)<<i for i,j in enumerate(S))
        z=x & ~sum(1<<j for j in S)
        faces[z]=faces.get(z,0)|(1<<y)
    return [best(q,len(S)) for q in faces.values()]
def test(D):
    ca=counts(D,7)
    print(sum(1<<x for x in D if x<64),sum(1<<(x-64) for x in D if x>=64),ca, sum(ca),flush=True)
    for t in range(13,-1,-1):
        e=sum(ca); b=114-len(D); h=64-len(D)
        f=min(b-1,b-(t+1)//2)
        if e+f<max(101-t,7*t): continue
        if any((r-1)*t>2*sum(sorted(ca)[:r])+r*h for r in range(2,8)): continue
        if any((r-1)*t>3*sum(sorted(ca)[:r])+2*h for r in [3,4]): continue
        print('passed',t,flush=True)
        for r in [3,4]:
            for S in sorted(combinations(range(7),r),key=lambda S:sum(ca[i] for i in S)):
                s=sum(ca[i] for i in S)
                p=profile(D,S)
                if s+sum(p)<(r-1)*t: print('killed',S,s,p,t,flush=True);return
        return
for x,y,z in [(19,51,115),(83,51,115),(87,115,127)]:
    test(A-{x}|{y,z})
