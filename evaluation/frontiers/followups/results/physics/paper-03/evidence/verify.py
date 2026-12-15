"""Standalone certificate using exact fractions. No call to the search code."""
import json
from fractions import Fraction as R
from math import isqrt
from pathlib import Path

if not __debug__:
    raise RuntimeError("Checks require assertions. Run without -O.")

L = R("0.50721400166168")
U = R("0.50721400166169")
m0 = R("6674266.242594094949")
W = R("6.816571179840476")
witness = list(map(R, ["7431.87918512377", "2919.71958914868",
                       "19396.84064674650", "7503.31179086480"]))
simple = list(map(R, [7432, 2920, 19397, 7503]))


def dot(u, v):
    assert len(u) == len(v)
    return sum(a*b for a, b in zip(u, v))


def mv(M, v):
    return [dot(row, v) for row in M]


def inv(M):
    """Gauss-Jordan elimination. Positive successive pivots check SPD."""
    n = len(M)
    assert all(len(row) == n for row in M)
    assert M == list(map(list, zip(*M)))
    I = [[R(i == j) for j in range(n)] for i in range(n)]
    A = [v + e for v, e in zip(M, I)]
    for j in range(n):
        p = A[j][j]
        assert isinstance(p, R) and p > 0
        A[j] = [a/p for a in A[j]]
        for i in range(n):
            if i != j and A[i][j]:
                A[i] = [a-A[i][j]*b for a, b in zip(A[i], A[j])]
    P = [row[n:] for row in A]
    assert [mv(M, col) for col in zip(*P)] == I
    return P


def score(z, P, m):
    residual = [zi-m for zi in z]
    return dot(residual, mv(P, residual))


def fit(z, P):
    weights = mv(P, [R(1)]*len(z))
    mu = dot(z, weights) / sum(weights)
    return mu, score(z, P, mu)


def p2(q):
    assert isinstance(q, R) and q >= qa > 0
    u = qa/q
    return u**15 * ((17-15*u)/2)**2


def stat(q):
    return (q-qa)*15/(4*qa)


def down(v, *, sqrt=False, digits=20):
    """Floor the displayed number or its square root to the indicated places."""
    assert isinstance(v, R)
    t = 10**digits
    if sqrt:
        i = isqrt((v.numerator*t*t)//v.denominator)
    else:
        i = (v.numerator*t)//v.denominator
    a, b = divmod(abs(i), t)
    return ("-" if i < 0 else "") + str(a) + "." + str(b).zfill(digits)


def line(label, q):
    print(label, "Q", down(q), "F", down(stat(q)), "tail", down(p2(q), sqrt=True))


def joint(b):
    """Fit all twenty rows directly at b, without using the envelope."""
    r2 = dot(b, mv(Ti, b))/s**2
    assert 0 <= r2 < 1
    V = [row[:] + (b if i == j else [R(0)]*4) for i, row in enumerate(S)]
    for k, row in enumerate(T):
        V.append([b[k] if i == j else R(0) for i in range(16)] + row)
    m, q = fit(x+y, inv(V))
    print("r", down(r2, sqrt=True), "r^2", down(r2), "mu", down(m))
    line("joint", q)
    return r2, q


raw = json.loads(Path("support/observations.json").read_text(),
                 parse_int=R, parse_float=R)
x, sx = map(list, zip(*raw['archive']['obs']))
j = int(raw['apparatus_id']) - 1
s = sx[j]
y = raw['current_estimates']
sy = [yi*k/10**7 for yi, k in zip(y, raw['relative_uncertainty_tenths_ppm'])]
assert len(x) == 16 and j == 1 and s == 160 and len(y) == len(sy) == 4
S = [[a*b*(i == k) for k, b in enumerate(sx)] for i, a in enumerate(sx)]
for k, l, rho in raw['archive']['links']:
    i, h = int(k)-1, int(l)-1
    S[h][i] = S[i][h] = sx[h]*sx[i]*rho
assert all(v == 0 for i, v in enumerate(S[j]) if i != j)
T = [[v*sy[i]*sy[k]/100 for k, v in enumerate(row)]
     for i, row in enumerate(raw['correlation_hundredths'])]
Si, Ti = inv(S), inv(T)
ma, qa = fit(x, Si)
print("archive mu", down(ma), "QA", down(qa))
print("Zero dependence")
r02, q0 = joint([R(0)]*4)
assert r02 == 0 and R("0.486")**2 < p2(q0) < R("0.487")**2

# Exact all-directions bound at m0. Use W only for w in the numerator.
a = (x[j]-m0)/s
G = score(x, Si, m0)-a*a
w2 = score(y, Ti, m0)
assert 0 < L < U < 1 and U-L == R(1, 10**14)
assert W > 0 and 0 < w2 < W*W and a > 0
B = G+w2+(a+L*W)**2/(1-L**2)
print("Radius lower bound", down(L), "at mu", down(m0))
print("G", down(G), "a", down(a), "w^2", down(w2), "w", down(w2, sqrt=True))
line("upper bound", B)
assert p2(B) > R("0.0500000000000012")**2 > R(1, 400)

# Independent direct witness and margins.
print("Tight witness")
r2, q = joint(witness)
assert L**2 < r2 < U**2 and p2(q) < R("0.0499999999999990")**2 < R(1, 400)
print("correlations", *[down(v/(s*si)) for v, si in zip(witness, sy)])

# Optional exact critical-value brackets display the score scale separately.
ql, qh = R("355.12136586900282"), R("355.12136586900283")
assert B < ql < qh < q and p2(ql) > R(1, 400) > p2(qh)
assert R("3.05556827590659") < stat(ql) < stat(qh) < R("3.05556827590660")
print("critical Q bracket", down(ql), down(qh))

# For the sharpness proof, bound H_R at three means, uniformly for L <= R <= U.
m1, m2 = max(y), x[j]
assert m1 < m0 < m2
a1 = (x[j]-m1)/s
w21 = score(y, Ti, m1)
assert w21 > 25 and a1 > 0
left = score(x, Si, m1)-a1*a1+w21+(a1+5*L)**2/(1-L**2)
middle = G+w2+(a+U*W)**2/(1-U**2)
right = score(x, Si, m2)  # a(m2)=0
assert left > 388 and middle < 356 and right > 1265
print("H lower at max(y)", down(left), "upper at m0", down(middle),
      "lower at x[j]", down(right))

# Two controls separated by one covariance unit.
print("Integer example")
r2_int, q_int = joint(simple)
assert r2_int < R("0.507219")**2 and p2(q_int) < R("0.049999")**2
print("Near miss")
miss = simple[:]
miss[2] -= 1
r2_miss, q_miss = joint(miss)
assert r2_miss < L**2 and p2(q_miss) > R("0.050007")**2
print("All certificate checks passed.")
