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

D=A-{19}|{51,115}
K={24,40,48,57,58,60,70,98,100,103,110,118}
ca=counts(D,7)
assert forest(D,7) and len(D)==58 and ca==[0,2,4,4,5,15,15]
assert K<=D and len(K)==12 and not sum(counts(K,7))
assert all(len(adjacent(D,x,7))<=1 for x in K)
assert sum(not adjacent(D,x,7) for x in D-K)==1
assert sum(profile(D,(0,1,2,3)))==23
for t in (12,13):
    f=50 if t==12 else 49
    assert 2*f+t<=2*56 and 2*45+t<=2*58 and 45+f>=max(101-t,7*t)
    for r in range(2,8):
        s=sum(ca[:r])
        assert (r-1)*t<=2*s+r*6
        if r in [3,4]: assert (r-1)*t<=3*s+2*6
    assert 3*t>10+23
# Positive control, genuine Q8 example in the supplied independent review.
L=0x1be4e41be41b1be4e41b1be41be4e403
R=0xe41b1be41be4c4131be4c413e40b2918
P={x for x in cube if (L>>x)&1}
Q={x for x in cube if (R>>x)&1}
X=P|{x+128 for x in Q}
assert forest(X,8) and len(X)==118 and min(counts(X,8))==len(P&Q)==1
for S in [(0,1,2),(0,1,2,3)]:
    assert sum(counts(Q,7)[i] for i in S)<=1+sum(profile(P,S))
print("Witness and positive control checked.")
