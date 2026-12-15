"""Direct counts, shifts, endpoint pairings, and two controls. Python 3, one CPU."""
from itertools import combinations
from collections import Counter
from time import process_time
from random import Random

started = process_time()
coverage = Counter()
witness = {}

def mark(key, example):
    coverage[key] += 1
    witness.setdefault(key, example)

def generate(gens, c):
    """All left elements via ordinary unbounded coin change."""
    dp = [1] + [0]*(c-1)
    for g in gens:
        for x in range(g, c):
            dp[x] |= dp[x-g]
    return dp

def literal(gens, c):
    m = gens[0]
    dp = generate(gens, c)
    if dp[-1]:
        return None
    left = [i for i,v in enumerate(dp) if i and v]
    sums = {x+y for x in left for y in left if x+y < c+m}
    if any(p in sums for p in gens):
        return None
    assert set(left)-sums == set(gens)
    q = (c+m-1)//m
    L = 1+len(left)
    D = sum(x>=c for x in sums)
    return q,L,D,len(gens)*L-q*D+q*m-c

def test(m,a,b,c):
    ex = m,a,b,c
    B = literal((m,m+1,a,b), c)
    if B is None:
        return
    q,L,D,E = B
    rho = q*m-c
    ap = {}
    ties = set()
    for k in range((c+m-1)//b+1):
        for j in range((c+m-1-k*b)//a+1):
            w = j*a+k*b
            for i in range((c+m-1-w)//(m+1)+1):
                y = w+i*(m+1)
                v = y,i,j,k
                z = y%m
                if z in ap and ap[z][0]==y:
                    ties.add(z)
                if z not in ap or v < ap[z]:
                    if z in ties and ap[z][0]!=y:
                        ties.discard(z)
                    ap[z] = v
    X = {(i,j,k) for y,i,j,k in ap.values()}
    assert len(X)==D
    if (c-1)%m in ap:
        assert ap[(c-1)%m][0]==c+m-1
        mark("last_residue",ex)
    depth = {}
    T = C = 0
    for x in X:
        i,j,k=x
        for r in range(3):
            if x[r]:
                assert x[:r]+(x[r]-1,)+x[r+1:] in X
        u = i*(m+1)+j*a+k*b
        assert (u+rho)//m==i+(j*a+k*b+rho)//m
        assert u//m==i+(j*a+k*b)//m
        depth[x]=q-(u+rho)//m
        T += (u+rho)//m-u//m
        C += (j*a+k*b)//m-j*a//m-k*b//m
    assert sum(depth.values())==L and 0<=T<=rho
    R = [L-sum(x[r]*g//m for x in X) for r,g in enumerate((m,a,b))]
    assert min(R)>=0 and E==sum(R)-C+rho-T
    if C: mark('mixed',ex)
    if T: mark('shift',ex)
    if rho: mark('nonaligned',ex)
    if ties: mark('ties',ex)
    if E==0: mark('zero',ex)
    charged = 0
    for r,g in ((1,a),(2,b)):
        h = min(2,g//m-1) # twice the payment per nonzero coordinate
        if not h:
            continue
        rows={}
        for x in X:
            key=x[3-r],x[0]
            rows[key]=max(rows.get(key,0),x[r])
        payment=0
        for (w,i),K in rows.items():
            x=(i,K,w) if r==1 else (i,w,K)
            base=depth[x]
            assert sum(depth[(i,t,w) if r==1 else (i,w,t)]-t*g//m for t in range(K+1)) >= (K+1)*base
            if base or not K:
                continue
            if (w,i+1) in rows:
                k=rows[w,i+1]
                y=(i+1,k,w) if r==1 else (i+1,w,k)
                assert depth[y] >= g//m*(K-k)-1
                assert 2*(k+1)*depth[y] >= h*(K+k)
                mark('next',ex)
            else:
                payment+=h*K
                y=(i,0,w) if r==1 else (i,w,0)
                assert h*K<=(i+1)*depth[y]
                mark('last',ex)
        assert 2*R[r]+payment>=h*sum(x[r]>0 for x in X)
        charged+=payment
    assert charged<=2*R[0]
    if b>=3*m or a>=2*m:
        mark('large',ex)
        assert E>0
    assert 2*E >= sum(min(2,g//m-1)*sum(x[r]>0 for x in X) for r,g in ((1,a),(2,b)))-2*C+2*(rho-T)
    for r,g in enumerate((m+1,a,b)):
        s=1+max(x[r] for x in X)
        if r==0:
            assert s<=min(a%m,b%m)
            mult,den = s+1,2
        else:
            mult,den=sum((t*g+m-1)//m for t in range(s)),s
        assert 3*E*den >= ((q-1)*den-4*mult)*D+(D-T+3*(rho-T))*den
        if (q-1)*den>=4*mult:
            mark('short'+str(r),ex)
            assert E>0
    assert E>=0
    coverage['valid']+=1

def checks():
    # Failed uncapped half charge example in the note.
    F=0
    for j in range(7):
        h=(6*j+4)//5
        n=max(7-h,0)
        F+=n*(n-1-2*(6*j//5)-int(h>6*j//5))
    assert F==-4
    # 0 is not a positive summand, and equal summands have to be included.
    # Four left primitives, but the adjacent pair is deliberately absent.
    assert literal((200,306,307,310),800)==(4,19,20,-4)
    # Adjacent pair with an exact nonnegative boundary.
    assert literal((13,14,17,19),26)==(2,5,10,0)
    # c-1 lies in the generated submonoid in this invalid instance.
    assert literal((13,14,17,19),28) is None
    for m in range(5,10):
        for c in range(m+4,m*(m-1)+1):
            dp=generate((m,m+1),c)
            if dp[-1]: continue
            for a,b in combinations((y for y in range(m+2,c) if not dp[y]),2):
                test(m,a,b,c)
    random = Random(3481903)
    for _ in range(1800):
        m=random.randrange(11,72)
        c=random.randrange(m+4,min(m*(m-1),m*12)+1)
        a,b=sorted(random.sample(range(m+2,min(c,4*m)),2))
        test(m,a,b,c)
    for ex in ((13,17,19,26),(110,126,171,550),(15,17,22,75),(61,64,88,490)):
        test(*ex)
    print('Controls passed')
    print('Coverage',dict(sorted(coverage.items())))
    for key in sorted(witness): print(key,witness[key])
    print('CPU %.4f s'%(process_time()-started))

if __name__=='__main__':
    checks()
