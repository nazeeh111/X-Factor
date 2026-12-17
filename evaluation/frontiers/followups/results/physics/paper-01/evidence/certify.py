"""Exact certificate. Run from a directory containing support/ and evidence/."""
import json
from fractions import Fraction as R
from math import isqrt
from pathlib import Path


def check(ok, name):
    if not ok:
        raise ArithmeticError(name)


def dot(a, b):
    check(len(a) == len(b), "dimensions")
    return sum(x*y for x, y in zip(a, b))


def solve(V, v):
    # Gauss-Jordan elimination in the given order. Each pivot is a diagonal
    # element of a successive Schur complement, so positivity also checks PD.
    n = len(v)
    check(len(V) == n and all(len(row) == n for row in V), "shape")
    check(all(V[i][k] == V[k][i] for i in range(n) for k in range(i)), "symmetry")
    rows = [[R(a) for a in row] + [R(b)] for row, b in zip(V, v)]
    for k in range(n):
        pivot = rows[k][k]
        check(pivot > 0, "positive pivot")
        rows[k] = [a / pivot for a in rows[k]]
        for i in range(n):
            t = rows[i][k]
            if i != k and t:
                rows[i] = [a - t*b for a, b in zip(rows[i], rows[k])]
    result = [row[-1] for row in rows]
    check([dot(row, result) for row in V] == v, "linear system")
    return result


def quad(V, v):
    return dot(v, solve(V, v))


def fit(z, V):
    weights = solve(V, [R(1)] * len(z))
    info = sum(weights)
    estimate = dot(weights, z) / info
    return info, estimate, quad(V, [a-estimate for a in z])


def show(label, value, root=False, digits=16):
    # Outward decimal intervals. For a root, floor(sqrt(u)) = isqrt(floor(u)).
    scale = 10**digits
    if root:
        a = isqrt(value.numerator * scale**2 // value.denominator)
        check(R(a,scale)**2 <= value < R(a+1,scale)**2, label)
    else:
        a = value.numerator * scale // value.denominator
        check(R(a,scale) <= value < R(a+1,scale), label)
    def fmt(i):
        return f"{i//scale}.{i%scale:0{digits}d}"
    check(a >= 0, "nonnegative displayed output")
    print(f"  {label:17s} [{fmt(a)}, {fmt(a+1)})")


def load():
    src = json.loads(Path("support/observations.json").read_text(), parse_float=R)
    x, sd = (list(map(R, vals)) for vals in zip(*src["archive"]["obs"]))
    j = src["apparatus_id"] - 1
    S = [[a*b*(i == k) for k,b in enumerate(sd)] for i,a in enumerate(sd)]
    for i,k,c in src["archive"]["links"]:
        i, k = i-1, k-1
        S[i][k] = S[k][i] = sd[i]*c*sd[k]
    y = list(map(R,src["current_estimates"]))
    sy = [a*u/10**7 for a,u in zip(y,src["relative_uncertainty_tenths_ppm"])]
    T = [[a*b*c/100 for b,c in zip(sy,row)]
         for a,row in zip(sy,src["correlation_hundredths"])]
    check((len(x),len(y),j,sd[j]) == (16,4,1,160), "archive setup")
    check(all(i == j or not S[j][i] for i in range(len(x))), "isolated row")
    return x, S, j, sd[j], y, T, sy


x, S, j, s, y, T, sy = load()
I, A, QA = fit(x,S)
J, Y, QY = fit(y,T)
check(min(I,J,QA,QY) > 0, "positive fitted summaries")


def stats(d):
    check(d >= 0, "increment")
    t = QA/(QA+d)
    f = 15*d/(4*QA)
    p2 = t**15*(17-15*t)**2/4
    show("increment", d)
    show("F", f)
    show("upper tail", p2, root=True)
    return f, p2


def assess(b):
    # Direct 20-row fit and a second calculation in only four dimensions.
    r2 = quad(T, b)/s**2
    check(0 <= r2 < 1, "admissible")
    full = [row + (b if i == j else [R(0)]*4) for i,row in enumerate(S)]
    full += [[v*(i == j) for i in range(16)] + row for v,row in zip(b,T)]
    _, mean, q = fit(x+y, full)
    d = q-QA
    h = [1-v/s**2 for v in b]
    w = [z-A-v*(x[j]-A)/s**2 for z,v in zip(y,b)]
    P = [[T[i][k]-b[i]*b[k]/s**2+h[i]*h[k]/I for k in range(4)]
         for i in range(4)]
    check(quad(P,w) == d, "prediction vs direct 20-point increment")
    show("radius", r2, root=True)
    show("joint mean", mean)
    show("joint Q", q)
    f,p2 = stats(d)
    return r2,f,p2


print("Input summaries")
for label,v in [("I",I), ("A",A), ("QA",QA), ("J",J), ("Y",Y), ("QY",QY)]:
    show(label,v)
check(Y < A < x[j], "mean ordering")
gap = (s*J*(x[j]-Y))**2 - (QY+J*(x[j]-Y)**2)
check(gap > 26, "positive left derivative at x_j for every R")
show("slope check",gap)

print("Zero cross-covariance")
r2,f,p2 = assess([R(0)]*4)
check(r2 == 0 and R(".48630")**2 < p2 < R(".48631")**2, "control")

low, high = R("0.507214001661"), R("0.507214001662")
m = R("6674266.242594")
Lbar = R("6.816571179384931")
q = quad(T,[z-m for z in y])
check(q == QY + J*(m-Y)**2 and 0 < q < Lbar**2, "upper square root")
print("Global upper bound on the increment for r <= lower endpoint")
u = abs(x[j]-m)/s
show("L(m)",q,root=True)
show("archive penalty", I*(m-A)**2)
D = I*(m-A)**2 + (Lbar+low*u)**2/(1-low**2)
f,p2 = stats(D)
check(p2 > R(".05000000000028")**2, "global non-crossing")

print("Tight witness")
b = [R("11.905434290972")*(m-z) for z in y]
for i,v in enumerate(b):
    show(f"b[{i+1}]", v, digits=18)
    show(f"correlation {i+1}", v/(s*sy[i]))
r2,f,p2 = assess(b)
check(low**2 < r2 < high**2 < 1, "tight radius")
check(R(".04999999999991")**2 < p2 < R(".04999999999992")**2, "tight crossing")
check(high-low == R(1,10**12), "enclosure width")

print("Integer witness")
r2,f,p2 = assess(list(map(R,[7432,2920,19397,7503])))
check(r2 < R(".507219")**2 and p2 < R(".049999")**2, "integer crossing")
print("All exact comparisons passed.")
