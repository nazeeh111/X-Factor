"""Rational certificate for the common-scale archive comparison. Python 3."""
import json
from fractions import Fraction as R
from math import isqrt
from pathlib import Path

data = json.loads(Path("support/observations.json").read_text(), parse_float=R)
x, sx = map(list, zip(*data["archive"]["obs"]))
y = data["current_estimates"]
sy = [R(v*n, 10_000_000) for v,n in zip(y, data["relative_uncertainty_tenths_ppm"])]
j = data["apparatus_id"] - 1
s = sx[j]
S = [[R(a*a if i == k else 0) for k in range(len(x))] for i,a in enumerate(sx)]
for i,k,rho in data["archive"]["links"]:
    S[i-1][k-1] = S[k-1][i-1] = rho*sx[i-1]*sx[k-1]
T = [[R(rho,100)*a*b for rho,b in zip(row,sy)]
     for row,a in zip(data["correlation_hundredths"],sy)]
assert len(S) == len(x) == 16 and len(T) == len(y) == 4
assert all(S[j][i] == 0 for i in range(len(x)) if i != j)

def inner(V, z, w):
    """z^T V^-1 w by simultaneous elimination of V,z,w. Check V positive definite."""
    n = len(V)
    assert n == len(z) == len(w)
    assert all(len(row) == n for row in V) and V == [list(row) for row in zip(*V)]
    B = [list(map(R, row+[u,v])) for row,u,v in zip(V,z,w)]
    result = R(0)
    for i,row in enumerate(B):
        d = row[i]
        assert d > 0
        result += row[-2]*row[-1]/d
        for h in range(i+1,n):
            scale = B[h][i]/d
            if scale:
                for k in range(i,n+2):
                    B[h][k] -= scale*row[k]
    return result

def fit(V,z):
    """Return (minimum discrepancy, GLS mean, quadratic coefficient)."""
    ones = [1]*len(z)
    a = inner(V, ones, ones)
    m = inner(V, z, ones)/a
    return inner(V,z,z) - a*m*m, m, a

def joint(b):
    return [row+(b if i==j else [0]*4) for i,row in enumerate(S)] + [
        [v if i==j else 0 for i in range(16)]+row for row,v in zip(T,b)]

def tail_sq(base, full, df=15):
    z = base/full
    assert 0 < z <= 1
    return z**df * (1+R(df,2)*(1-z))**2

def root_floor(q, places):
    assert q >= 0
    return R(isqrt((q.numerator*10**(2*places))//q.denominator),10**places)

def short(q, places=15):
    """Truncate nonnegative rationals downward for display."""
    assert q >= 0
    v,t = divmod(q.numerator*10**places//q.denominator, 10**places)
    return f'{v}.{t:0{places}d}'

def root_text(q, places=15):
    return short(root_floor(q, places), places)

def omit(v):
    return v[:j]+v[j+1:]

SA = [omit(row) for row in omit(S)]
qa,ma,wa = fit(S,x)
qo,mo,wo = fit(SA,omit(x))
qy,my,wy = fit(T,y)

def old(m):
    return qo + wo*(m-mo)**2

def new(m):
    return qy + wy*(m-my)**2

def summary(name, base, full, df=15):
    f = R(df,4)*(full/base-1)
    p2 = tail_sq(base, full, df)
    print(name, "Q", short(full,18), "F", short(f,18), "tail", root_text(p2,18))
    return p2

def verify():
    print("Displays truncate downward. All decisions use rational arithmetic.")
    print("j (one-based)", j+1, "s", s, "current uncertainties", *[short(v,7) for v in sy])
    for name,v in [("other old",(qo,mo,wo)), ("archive",(qa,ma,wa)), ("current",(qy,my,wy))]:
        print(name, "(min,mean,weight)", *[short(k,18) for k in v])
    assert qy > 25 and mo < x[j] and my < x[j]
    # Left derivative sign test at m = x_j. Both sides are positive.
    assert (s*wy*(x[j]-my))**2 > new(x[j])
    print("derivative test",short(wy*(x[j]-my),12),">",root_text(new(x[j])/s**2,12))
    zero = joint([0]*4)
    q0,_,_ = fit(zero,x+y)
    p0 = summary("zero cross-covariance",qa,q0)
    assert R("0.48630")**2 < p0 < R("0.48631")**2
    excl = [omit(row) for row in omit(zero)]
    pe = summary("excluding row j (control only)",qo,fit(excl,omit(x)+y)[0],14)
    assert R("0.38228")**2 < pe < R("0.38229")**2

    L, U = R("0.50721400166"), R("0.50721400167")
    m = R("6674266.2425941")
    C = new(m)
    a = (x[j]-m)/s
    N = root_floor(C,24) + R(1,10**24)
    assert 0 < L < U < 1 and U-L == R(1,10**11)
    assert a > 0 and (N-R(1,10**24))**2 <= C < N**2
    assert N == R("6.816571179864708763035591")
    Hup = old(m)+(a*a+C+2*L*a*N)/(1-L*L)
    assert Hup < R("355.121365868247")
    print("Trial A,C,a,N",short(old(m),18),short(C,18),short(a,18),short(N,24))
    p_lower = summary("upper bound on Q at or below L (tail lower bound)",qa,Hup)
    assert p_lower > R("0.05000000000069")**2

    b = list(map(R, ("7431.879185","2919.719589","19396.840647","7503.311791")))
    r2 = inner(T,b,b)/(s*s)
    rlo, rhi = R("0.507214001666215038"), R("0.507214001666215039")
    assert L**2 < rlo**2 < r2 < rhi**2 < U**2
    Q,mu,_ = fit(joint(b),x+y)
    assert R("355.121365871039") < Q < R("355.121365871040")
    assert max(y) < mu < x[j]
    # Independent identity at the fitted mean, from conditioning the old row.
    d = inner(T, b, [v-mu for v in y])/s
    assert Q == old(mu)+new(mu)+((x[j]-mu)/s-d)**2/(1-r2)
    print("witness radius",root_text(r2,18),"mean",short(mu,18))
    print("pairwise correlations",*[short(v/(s*t),15) for v,t in zip(b,sy)])
    p_upper = summary("witness",qa,Q)
    assert p_upper < R("0.04999999999813")**2

    # The exact critical Q lies between these rational bounds.
    c0, c1 = R("355.1213658690028"), R("355.1213658690029")
    assert Hup < c0 < c1 < Q
    assert tail_sq(qa,c0) > R(1,400) > tail_sq(qa,c1)
    print("critical F between",short(R(15,4)*(c0/qa-1),18),"and",
          short(R(15,4)*(c1/qa-1)+R(1,10**18),18))

    b4 = list(map(R, ("7431.8792","2919.7196","19396.8406","7503.3118")))
    assert inner(T,b4,b4)/s**2 < 1
    assert summary("failed four-place rounding",qa,fit(joint(b4),x+y)[0]) > R(1,400)
    print("Verified",short(L,11),"< threshold <= witness radius <",
          short(rhi,18),"<",short(U,11))

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Run without optimization, so all assertions execute")
    verify()
