"""Alternative rational-polynomial verification. Uses only the coefficient data."""
from spectral import rows, PAD
from math import comb

def mul(u,v):
    w=[0]*(len(u)+len(v)-1)
    for i,a in enumerate(u):
        for j,b in enumerate(v):
            w[i+j]+=a*b
    return w
def combine(c,polys):
    assert len(c)==len(polys)
    return [sum(a*v for a,v in zip(c,terms)) for terms in zip(*polys)]
def powers(u):
    p=[[1]]
    for i in range(9):p.append(mul(p[-1],u))
    return p
def basis(l,r,d,band):
    # For s>=0 let t=u/v with u=l+r*s and v=d+d*s.
    # Return v^9 times each basis function after this substitution.
    u,v=powers([l,r]),powers([d,d])
    g=combine([1,1,-6,-3],[u[3],mul(u[2],v[1]),mul(u[1],v[2]),v[3]])
    g2=mul(g,g)
    h=[mul(u[k],v[9-k]) for k in range(7)]
    h+=[v[9] if band==j else [0]*10 for j in (-1,1)]
    h+=[mul(mul(g2,u[1]),v[2]),mul(g2,g)]
    assert all(len(poly)==10 for poly in h)
    return h
def verify():
    if not __debug__: raise ValueError("enable assertions")
    C=[[r[0]+PAD]+r[1:] for r in rows]
    # Independently enclose the endpoints using coarser rational bounds.
    D=10**6
    assert 2449489**2<6*D*D<2449490**2
    pieces=64
    checks=0
    for band,l,r in ((-1,-3*D,-2449489),(0,-D,0),(1,2*D,2449490)):
        for i in range(pieces):
            h=basis(l*pieces+(r-l)*i, l*pieces+(r-l)*(i+1), D*pieces, band)
            for row in C:
                assert min(combine(row,h))>=0
                checks+=1
    print('Nonnegative coefficient checks (polynomials)',checks)
    # Count length-at-most-six closed walks reducing to empty by a height DP.
    h=[1]+[0]*7
    M=[]
    for k in range(7):
        M.append(50*h[0]-4**k)
        h=[h[1],4*h[0]+h[2]]+[3*h[j-1]+h[j+1] for j in range(2,7)]+[0]
    assert all(r[9]>=0 and r[10]<=0 for r in C)
    tests=0
    # The spectral part even works without exploiting divisibility after a<=24.
    for a in range(25):
        for n in range(50):
            for p in range(50-n):
                v=M[:6]+[M[6]+2*(3*(50-a)+4*a),n,p,4*(50-a)-4*a-4*3**2,-3**3]
                assert min(sum(x*y for x,y in zip(r,v)) for r in C)<0
                tests+=1
    print('Eliminated triples (a,n,p)',tests)
    # Orbit identity for the separate upgrade calculation.
    for k in range(2,7):
        invariant=sum(comb(38,i)*comb(6,k-2*i) for i in range(k//2+1))
        expected=(comb(82,k)+invariant)//2
        out=open('evidence/k%d.log'%k).read().splitlines()[-1].split()
        assert out[0]=='COMPLETE' and ('reps=%d'%expected) in out and ('sets=%d'%comb(82,k)) in out
    print('Orbit count checks passed')
if __name__=='__main__':verify()
