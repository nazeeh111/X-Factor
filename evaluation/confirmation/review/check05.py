"""Construct sharp R05 feasible measures and prove inequality signs by factorization."""
from derive05 import *
def divide(C,r):
    # ascending coefficient order, exact
    B=[C[-1]]
    for x in C[-2:0:-1]:B.insert(0,x+r*B[0])
    assert C[0]==-r*B[0],(C,r,C[0]+r*B[0])
    return B
def bernstein(C,l,h):
    # coefficients sum_i c_i t^i of (1+t)^d p((l+h*t)/(1+t))
    d=len(C)-1
    return [sum(c*comb(i,j)*l**(i-j)*h**j*comb(d-i,k-j) for i,c in enumerate(C) for j in range(i+1) if 0<=k-j<=d-i) for k in range(d+1)]
def prove(C,s,mid,sign):
    # sign is +1 for upper, -1 for lower
    for l,h,v in [(-6,-2,0),(2,6,1)]:
        R=[(x-v*(i==0))*sign for i,x in enumerate(C)]
        for p in s:
            if p==l:R=divide(R,p)
            elif p==h:R=[-x for x in divide(R,p)]
            elif l<p<h:R=divide(divide(R,p),p)
        B=bernstein(R,l,h)
        print('band',l,h,'residue',R,'Bernstein',B)
        assert min(B)>0
def moment(z):return [u+v*z for u,v in zip(a,b)]
def interior(z,known):
    p=[1]
    for r in known:
        p=[x-r*y for x,y in zip([0]+p,p+[0])]
    m=moment(z)
    return sum(x*y for x,y in zip(p,m[1:]))/sum(x*y for x,y in zip(p,m))
ans={'variance':v,'old':[1,2],'poly':[mu**2-v,-2*mu],'gap':rational(gap)}
for side,sign,known,z in [('lo',-1,[-6,-2,6],Q(1)),('hi',1,[-6,2,6],-a[3]/b[3])]:
    mid=interior(z,known)
    s=sorted(known+[mid])
    print('nodes',s,'drift',z)
    W=solve([[x**i for x in s] for i in range(4)],moment(z)[:4])
    assert min(W)>0
    assert all(2<=abs(x)<=6 for x in s)
    assert all(sum(w*x**i for x,w in zip(s,W))==m for i,m in enumerate(moment(z)))
    H=sum(w for x,w in zip(s,W) if x>0)
    C=dual(s,z,[mid])
    print('dual',C,'H',H,'W',W)
    prove(C,s,mid,sign)
    for u in [-1,1]:
        assert sign*(sum(x*y for x,y in zip(C,moment(u)))-H)<=0
    print('slope',sum(x*y for x,y in zip(C,b)))
    ans['z'+side]=rational(z)
    ans['low' if side=='lo' else 'high']=rational(H)
    ans['mix'+side]=[rational(x+mu)+rational(w) for x,w in zip(s,W)]
    ans['d'+side]=integral(ordinary(C))
print(json.dumps(ans))
Path(__file__).with_suffix('.json').write_text(json.dumps(ans))
