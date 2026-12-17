"""Rational checks from the supplied observations. No floating point in the decisions."""
from fractions import Fraction as R
import json
from pathlib import Path

ORIGIN = 6674300

def observations():
    data = json.loads(Path("support/observations.json").read_text(), parse_float=R)
    x, sd = map(list, zip(*data["archive"]["obs"]))
    j = data["apparatus_id"] - 1
    y = data["current_estimates"]
    sig = [R(v*k, 10_000_000) for v,k in zip(y, data["relative_uncertainty_tenths_ppm"])]
    S = [[R(a*a if i==l else 0) for i in range(len(x))] for l,a in enumerate(sd)]
    for l, i, rho in data["archive"]["links"]:
        S[l-1][i-1] = S[i-1][l-1] = rho*sd[l-1]*sd[i-1]
    T = [[R(rho, 100)*sig[l]*sig[i] for i,rho in enumerate(row)]
         for l,row in enumerate(data["correlation_hundredths"])]
    assert len(x) == 16 and len(y) == 4 and 0 <= j < len(x)
    assert all(S[j][i] == 0 for i in range(len(x)) if i != j)
    return x, S, j, sd[j], y, T, sig

def coefficients(z, V, origin=ORIGIN):
    """Return A,B,C in Q(origin+h) = A h^2 - 2 B h + C, before fitting."""
    n = len(z)
    M = [list(map(R,row)) for row in V]
    assert len(M)==n and all(len(row)==n for row in M)
    assert all(M[i][k]==M[k][i] for i in range(n) for k in range(i))
    a = [R(v-origin) for v in z]
    d = [R(1)] * n
    A = B = C = R(0)
    for k in range(n):
        # Conditional residual a[k]-h*d[k] with variance pivot.
        pivot = M[k][k]
        assert pivot > 0
        A += d[k]*d[k]/pivot
        B += a[k]*d[k]/pivot
        C += a[k]*a[k]/pivot
        for i in range(k+1,n):
            scale = M[i][k]/pivot
            a[i] -= scale*a[k]
            d[i] -= scale*d[k]
            for l in range(k+1,n):
                M[i][l] -= scale*M[k][l]
    assert A > 0
    return A,B,C

def value(poly, mu):
    A,B,C = poly
    h = mu - ORIGIN
    return A*h*h - 2*B*h + C

def minimum(poly):
    A,B,C = poly
    return ORIGIN+B/A, C-B*B/A

def without(z, V, j):
    return ([v for i,v in enumerate(z) if i!=j],
            [[a for k,a in enumerate(row) if k!=j] for i,row in enumerate(V) if i!=j])

def joint(S, j, T, b):
    upper = [row + (b if i==j else [0]*len(T)) for i,row in enumerate(S)]
    lower = [[v if k==j else 0 for k in range(len(S))] + row for v,row in zip(b,T)]
    return upper + lower

def f_stat(qa, q, df=15):
    assert q >= qa > 0
    return df*(q-qa)/(4*qa)

def p2(qa, q, df=15):
    assert q >= qa > 0
    t = qa/q
    return t**df * (df+2-df*t)**2 / 4

def decimal_floor(x, sqrt=False, places=17):
    """Downward truncation of a nonnegative rational or its square root."""
    from math import isqrt
    assert x >= 0
    scale = 10**places
    n = x.numerator * scale // x.denominator
    if sqrt:
        n = isqrt(x.numerator * scale**2 // x.denominator)
    return f"{n//scale}.{n%scale:0{places}d}"

def show_fit(label, qa, fit, df=15):
    mu,q = minimum(fit)
    print(label)
    print("  mu =", decimal_floor(mu), "  Q =", decimal_floor(q))
    print("  F  =", decimal_floor(f_stat(qa,q,df)), "  p =", decimal_floor(p2(qa,q,df),True))

def check():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    x,S,j,s,y,T,sig = observations()
    old = coefficients(x,S)
    xo,So = without(x,S,j)
    other = coefficients(xo,So)
    current = coefficients(y,T)
    mu_a,qa = minimum(old)
    assert minimum(current)[1]>0
    print("Every numerical display is rounded down to 17 places.")
    print("archive mu =", decimal_floor(mu_a), "  QA =", decimal_floor(qa))
    independent = coefficients(x+y, joint(S,j,T,[0]*4))
    assert independent == tuple(a+b for a,b in zip(old,current))
    show_fit("full archive, b zero", qa, independent)
    excluded = tuple(a+b for a,b in zip(other,current))
    show_fit("comparison control only, omitting j", minimum(other)[1], excluded, 14)

    # Constants are decimal rationals, not binary approximations.
    L = R("0.507214001661")
    H = R("0.507214001662")
    m = R("6674266.2425941")
    qlo = R("355.1213658689")
    qhi = R("355.12136586904")
    assert 0 < L < H < 1 and H-L == R(1,10**12)
    assert minimum(independent)[1] < qlo < qhi
    assert p2(qa,qlo) - R(1,400) > R(9,10**15)
    assert R(1,400) - p2(qa,qhi) > R(3,10**15)
    print("p at qlo =", decimal_floor(p2(qa,qlo), True))
    print("p at qhi =", decimal_floor(p2(qa,qhi), True))

    # Envelope inequality at a single trial mean, uniformly over all r <= L.
    qm = value(other,m)
    v2 = value(current,m)
    u = abs(x[j]-m)/s
    print("trial Qminus =", decimal_floor(qm), "  v^2 =", decimal_floor(v2), "  |u| =", decimal_floor(u))
    def above_envelope(q):
        d = (q-qm-v2)*(1-L**2)-u**2-L**2*v2
        return d>0 and d*d>4*u*u*L*L*v2
    assert above_envelope(qlo - R(2,10**10))
    assert not above_envelope(R("355.12136586869"))

    # Check by the original 20-row fit and by conditioning the old apparatus
    # observation on the four newer ones. r^2 comes from a separate T solve.
    def witness(name, b, low, high):
        _, Bt, Ct = coefficients(b,T,0)
        r2 = Ct/(s*s)
        assert 0 <= low and low*low < r2 < high*high < 1
        joint_poly = coefficients(x+y,joint(S,j,T,b))
        plus = coefficients([a+d for a,d in zip(y,b)],T)[2]
        cross = (plus-current[2]-Ct)/2
        delta = x[j]-ORIGIN-cross
        slope = 1-Bt
        add = (slope*slope, slope*delta, delta*delta)
        assert joint_poly == tuple(a+c+d/(s*s-Ct) for a,c,d in zip(other,current,add))
        q = minimum(joint_poly)[1]
        assert q - qhi > R(38,10**12)
        assert p2(qa,q) < R(1,400)
        assert all(0 < bi < s*ti for bi,ti in zip(b,sig))
        show_fit(name, qa, joint_poly)
        print("  r^2 =", decimal_floor(r2), "  r =", decimal_floor(r2,True))
        print("  pairwise correlations =", *(decimal_floor(a/(s*t)) for a,t in zip(b,sig)))

    fine = list(map(R, ("7431.879185126","2919.719589150","19396.840646753","7503.311790867")))
    witness("sharp witness", fine, L, H)
    witness("integer witness", [7432,2920,19397,7503], L, R("0.507219"))

    # Strict sign information for an exact optimizer at the threshold.
    assert minimum(other)[0] < x[j] and value(other,x[j]) > 1265 > qhi
    assert max(y) < x[j]
    half = (other[0]+current[0])*(max(y)-ORIGIN) - other[1] - current[1]
    assert half < R("-0.11") and H*H*current[0] < R(1,s*s)
    print("Qminus(xj) =", decimal_floor(value(other,x[j])))
    print("negative half derivative of Qminus+v^2 at max y =", decimal_floor(-half))
    print("H^2 s^2 times current precision =", decimal_floor(H*H*s*s*current[0]))
    print("All rational inequalities and positive pivots verified.")

if __name__ == "__main__":
    check()
