"""Arithmetic discriminators. Run via python3 -B check.py with assertions enabled."""
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import product
from random import Random
from time import process_time

assert __debug__
start = process_time()
counts = Counter()
examples = {}
def record(key, data):
    counts[key] += 1
    examples.setdefault(key, data)

def weightset(coins, cap):
    """Use repeated exact sumsets. No residue representation or DP recurrence."""
    values = layer = {0}
    for _ in range(cap // min(coins)):
        layer = {v+g for v in layer for g in coins if v+g < cap}
        if not layer:
            break
        values = values | layer
    return values

def literal(coins, c):
    m = min(coins)
    left = weightset(coins, c)
    assert c-1 not in left and max(coins)<c
    positive = sorted(left - {0})
    sums = {a+b for a in positive for b in positive if a<=b and a+b<c+m}
    assert left - sums - {0} == set(coins)
    q = (c+m-1)//m
    L = len(left)
    D = sum(x >= c for x in sums)
    return q, L, D, 4*L - q*D + q*m-c

def words(m, a, b, upper, raw=True):
    u=m+1
    best={}
    for k in range((upper-1)//b+1):
        for j in range((upper-1-k*b)//a+1):
            for i in range((upper-1-j*a-k*b)//u+1):
                w = i*u+j*a+k*b
                key = (w, i+j*(a%m)+k*(b%m) if raw else 0, i,j,k)
                if w%m not in best or best[w%m]>key:
                    best[w%m] = key
    return {key[2:]:key[0] for key in best.values()}

def test(m,a,b,c, known=None):
    assert m+1<a<b<c
    q,L,D,E = literal((m,m+1,a,b), c)
    rho = q*m-c
    data=m,a,b,c,q,L,D,E
    X = words(m,a,b,c+m) if known is None else {x:w for x,w in known.items() if w<c+m}
    assert len(X)==D
    l = {x:(c+m-1-w)//m for x,w in X.items()}
    assert sum(l.values())==L
    T=C=0
    R=[L,L,L]
    U=[0,0,0]
    rows = [defaultdict(list) for _ in range(3)]
    mixed=[]
    for x,w in X.items():
        i,j,k = x
        assert w//m == i+(j*a+k*b)//m
        assert (w+rho)//m == i+(j*a+k*b+rho)//m
        if w%m == (c-1)%m:
            assert w==c+m-1
            record("terminal", data)
        T += (w+rho)//m-w//m
        Cx = (j*a+k*b)//m -j*a//m - k*b//m
        assert Cx in (0,1)
        C += Cx
        if Cx:
            mixed.append(x)
        for d,g in enumerate((m+1,a,b)):
            y=list(x)
            y[d]-=1
            if x[d]:
                assert tuple(y) in X
                U[d] += 1
            R[d] -= x[d]*g//m
            rows[d][x[:d]+x[d+1:]].append((x[d],l[x]))
    assert T<=rho and T<D and C<min(U[1:])
    assert E==sum(R)-C+rho-T
    for d,g in enumerate((m+1,a,b)):
        assert R[d]>=0
        top = 0
        for line in rows[d].values():
            line.sort()
            assert [x[0] for x in line]==list(range(len(line)))
            last=line[-1][1]
            for t,dep in line:
                assert dep>=last+(len(line)-1-t)*g//m
            top+=len(line)*last
        assert R[d]>=top
        if d==0: assert R[d]==top
        s=max(map(len,rows[d].values()))
        twice_sum_A=s*(s+1) if d==0 else 2*sum((t*g+m-1)//m for t in range(s))
        assert 3*s*E >= ((q-1)*s-2*twice_sum_A)*D+s*(D-T+3*(rho-T))
        if q*s>=2*twice_sum_A+s: assert E>0
    assert 2*sum(R)>=min(2,a//m-1)*U[1]+min(2,b//m-1)*U[2]
    if a>=2*m or b>=3*m:
        assert E>0
        record("large",data)
    if q>=2*min(a%m,b%m)+3:
        assert E>0
        record("narrow",data)
    if rho: record("unaligned",data)
    if mixed: record("mixed",data)
    if mixed and rho: record("mixed_unaligned",data)
    if mixed and a<2*m and b<3*m:
        for i,ja,kb in mixed:
            for v,g,n,j in [(a,b,ja,kb),(b,a,kb,ja)]:
                H,k=divmod(v,m)
                if H==1 and v!=a: continue
                wraps=[]
                for t in range(1,n+1):
                    N,r=divmod(t*k+j*(g%m),m)
                    if r>=k: continue
                    p=j*(g//m)+N
                    d=t*k-r
                    w=t*v+j*g
                    assert (0,t,j) in X if v==a else (0,j,t) in X
                    assert N>=1 and H+3<=r<k and 1<=t<=(r-3)//H
                    assert 2<=p<=r-H*t-1 and 1<=j<p
                    assert d>0 and j*g==p*m-d and c>=w-m+1
                    assert w<r*(m+1) and (r,0,0) not in X
                    if q>2*r+2: assert E>0
                    wraps.append((H,k,t,j,p,r,N))
                assert wraps
                record("prefix_H"+str(H), (data,wraps))
                if len(wraps)>1: record("multiple_wraps", (data,wraps))
                if wraps[-1][-1]>1: record("N_gt_one",(data,wraps))
    # No bound on m is used by this equality criterion.
    equality=False
    if rho==0 and q*(b-m)<m:
        offsets={i+j*(a-m)+k*(b-m) for i in range(q+1)
                 for j in range(q-i+1) for k in range(q-i-j+1)}
        equality=len(offsets)==(q+1)*(q+2)*(q+3)//6
    if min(a%m,b%m)<=12:
        assert E>=0 and (E==0)==equality
        if mixed: assert E>0
    if E==0: record("equality_q"+str(q),data)
    if E<0: raise AssertionError(("possible counterexample",data))
    record("tests",data)
    return data

def examples_and_small():
    assert literal((200,306,307,310),800)==(4,19,20,-4)
    assert literal((13,14,17,19),26)==(2,5,10,0)
    # A tie splits the two choices of normal form.
    lex=words(20,25,38,68,False)
    raw=words(20,25,38,68,True)
    assert lex[(0,1,1)]==raw[(3,0,0)]==63
    assert (0,1,1) not in raw and (3,0,0) not in lex
    print("Tie at 63. Plain lex", (0,1,1), "raw", (3,0,0))
    for case in [(13,17,19,26),(80,84,96,240),(126,131,151,504),
                 (20,25,38,48),(20,25,39,45),(20,25,39,48),
                 (20,39,46,66),(16,22,30,59)]:
        print("Case m,a,b,c,q,L,D,E",test(*case))
    for m in range(5,16):
        cap=min(m*(m-1),6*m)
        for a in range(m+2,cap):
            if a in weightset((m,m+1),a+1): continue
            small=weightset((m,m+1,a),cap)
            for b in range(a+1,cap):
                if b in small: continue
                vals=weightset((m,m+1,a,b),cap+m)
                known=words(m,a,b,cap+m)
                for c in range(b+1,cap+1):
                    if c-1 not in vals: test(m,a,b,c,known)
    rng=Random(588155)
    for _ in range(1300):
        m=rng.randrange(20,240)
        q=rng.randrange(3,16)
        a=rng.randrange(m+2,2*m)
        b=rng.randrange(a+1,3*m)
        if b in weightset((m,m+1,a),b+1): continue
        c=q*m-rng.randrange(m)
        if c<=b or c-1 in weightset((m,m+1,a,b),c): continue
        test(m,a,b,c)
    for key in sorted(counts):
        print(key,counts[key],"first",examples[key])

def affine():
    """Independent word comparisons with exact (A,Z) at small and large m."""
    nstarts=ngaps=nequal=ngrow=0
    for H,k,t,j,p,r in [(1,5,1,1,2,4),(2,6,1,1,2,5),
                         (1,10,1,2,3,5),(2,10,1,2,3,6),
                         (1,10,1,3,5,7),(2,11,1,3,5,8),
                         (1,12,2,3,5,8),(2,12,2,3,5,10)]:
        d=t*k-r
        Q=2*r+2
        B=Q*(j*k+d)+j
        coeffs=set()
        for x0 in range(Q+1):
            for x1 in range(Q-x0+1):
                for xv in range(Q-x0-x1+1):
                    for xg in range(Q-x0-x1-xv+1):
                        A=j*(x0+x1+H*xv)+p*xg
                        Z=j*x1+j*k*xv-d*xg
                        coeffs.add((A,Z))
        order=sorted(coeffs)
        for first in range(B+1,B+j+1):
            if (p*first-d)%j:continue
            prior=None
            for m in [first,first+j,first+23451*j]:
                v=H*m+k
                g=(p*m-d)//j
                assert min(v,g)>m+1 and max(v,g)<3*m
                assert max(v,g) not in weightset((m,m+1,min(v,g)),max(v,g)+1)
                scaled=[A*m+Z for A,Z in order]
                assert all(x%j==0 for x in scaled)
                vals=[x//j for x in scaled]
                assert all(a<b for a,b in zip(vals,vals[1:]))
                small={n for n in vals if n<(Q+1)*m}
                assert small==weightset((m,m+1,v,g),(Q+1)*m)
                lo=max(v,g,t*v+j*g-m)+1
                def score(c):
                    L=bisect_left(vals,c)
                    D=bisect_left(vals,c+m)-L
                    q=(c+m-1)//m
                    return (L,D,q,4*L-q*D+q*m-c)
                accepted={}
                for h,c in enumerate(vals):
                    if not lo<=c<=Q*m or c-1 in small:continue
                    L,D,q,E=score(c)
                    A,Z=order[h]
                    assert q*j>=A and E>=0
                    accepted[(A,Z)]=(L,D,q,E)
                    if m==first:
                        nstarts+=1
                        for z in range(max(lo,vals[h-1]+2),c):
                            L0,D0,q0,E0=score(z)
                            assert z not in small and z-1 not in small
                            assert (L0,q0)==(L,q) and D0<=D and E0>E
                            ngaps+=1
                if prior is not None:
                    assert accepted.keys()==prior.keys()
                    for az,(L,D,q,E) in accepted.items():
                        l0,d0,q0,e0=prior[az]
                        assert (L,D,q)==(l0,d0,q0) and E>=e0
                        if E==e0: nequal+=1
                        if E>e0: ngrow+=1
                prior=accepted
    assert min(nstarts,ngaps,nequal,ngrow)>0
    print("Affine occupied starts",nstarts,"dominated gaps",ngaps,
          "flat",nequal,"increasing",ngrow)

if __name__=="__main__":
    examples_and_small()
    affine()
    print("CPU seconds",round(process_time()-start,5))
