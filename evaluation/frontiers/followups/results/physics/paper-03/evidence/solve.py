"""Exact input assembly and quadratic reductions, with optional decimal search."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from pathlib import Path
import json

CENTER = 6674300

def inputs():
    raw = json.loads(Path("support/observations.json").read_text(), parse_float=Q)
    x, sx = map(list, zip(*raw['archive']['obs']))
    j = raw['apparatus_id'] - 1
    n = len(x)
    S = [[Q(sx[i]**2 if i == k else 0) for k in range(n)] for i in range(n)]
    for a, k, rho in raw['archive']['links']:
        S[a-1][k-1] = S[k-1][a-1] = Q(rho) * sx[a-1] * sx[k-1]
    y = raw['current_estimates']
    sy = [Q(y[i] * u, 10**7) for i, u in enumerate(raw['relative_uncertainty_tenths_ppm'])]
    T = [[Q(rho,100)*sy[i]*sy[k] for k,rho in enumerate(row)]
         for i,row in enumerate(raw['correlation_hundredths'])]
    assert (n,len(y),j,sx[j]) == (16,4,1,160)
    assert all(S[j][i] == 0 for i in range(n) if i != j)
    return x,S,y,T,j,sx[j],sy

def quadratic(z,V):
    """Exact f(m) = A*m^2 - 2*B*m + C with residual z - (CENTER+m)*1.
    Eliminate the covariance and both right hand sides together."""
    n = len(z)
    M = [list(row) + [Q(1), Q(z[i]-CENTER)] for i,row in enumerate(V)]
    A = B = C = Q(0)
    for j in range(n):
        p = M[j][j]
        assert p > 0
        u, v = M[j][-2:]
        A += u*u/p
        B += u*v/p
        C += v*v/p
        for i in range(j+1,n):
            if M[i][j] == 0:
                continue
            t = M[i][j]/p
            for k in range(j+1,n+2):
                M[i][k] -= t * M[j][k]
    assert A > 0
    return A,B,C

def minimum(q):
    A,B,C = q
    return B/A,C-B*B/A

def value(q,m):
    A,B,C = q
    return (A*m-2*B)*m+C

def assemble(S,T,j,b):
    return [row + (list(b) if i == j else [Q(0)]*len(T)) for i,row in enumerate(S)] + [
        [bi if k == j else Q(0) for k in range(len(S))] + row
        for bi,row in zip(b,T)]

def tail_squared(qa,q):
    assert q >= qa > 0
    u = qa/q
    return u**15 * ((17-15*u)/2)**2

def decimal(v):
    return D(v.numerator)/D(v.denominator)

def search():
    x,S,y,T,j,s,sy = inputs()
    a0 = x[j]-CENTER
    old = quadratic(x,S)
    rest = tuple(map(decimal, (old[0]-Q(1,s*s),old[1]-Q(a0,s*s),
                                 old[2]-Q(a0*a0,s*s))))
    new = tuple(map(decimal, quadratic(y,T)))
    qa = decimal(minimum(old)[1])
    print("archive mean, Q",decimal(minimum(old)[0])+CENTER, qa)
    q0 = decimal(minimum(quadratic(x+y,assemble(S,T,j,[0]*len(y))))[1])
    print("zero b Q, p",q0,tail_squared(qa,q0).sqrt())
    def envelope(r):
        # Search where (x[j]-mu) is positive.
        lo,hi = D(-5000),D(a0)
        def trial(m):
            a = (a0-m)/s
            w = value(new,m).sqrt()
            ap = -D(1)/s
            wp = (new[0]*m-new[1])/w
            k = (a+r*w)/(1-r*r)
            h = value(rest,m)+w*w+(a+r*w)*k
            g = rest[0]*m-rest[1]+w*wp+k*(ap+r*wp)
            return g,h,w
        assert trial(lo)[0]<0<trial(hi)[0]
        for _ in range(160):
            m = (lo+hi)/2
            if trial(m)[0] > 0:
                hi = m
            else:
                lo = m
        _,h,w = trial(m)
        return h,m,w
    low,high = D(0),D("0.99")
    for _ in range(150):
        r = (low+high)/2
        h,m,w = envelope(r)
        if tail_squared(qa,h)*400>1:
            low = r
        else:
            high = r
    print("candidate r, mu, H, F",r,m+CENTER,h,(h/qa-1)*15/4)
    print("norm and multiplier",w,s*r/w)
    b = [(m+CENTER-yi)*s*r/w for yi in y]
    print("b",*b)
    print("correlations", *[bi/(s*decimal(si)) for bi,si in zip(b,sy)])

if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 57
        search()
