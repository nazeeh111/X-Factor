"""Alternative exact check via integer determinants of contrast covariances."""
from fractions import Fraction as F
from math import lcm
from pathlib import Path
import json

if not __debug__:
    raise SystemExit("Run without -O to execute the comparisons.")

data = json.loads(Path("support/observations.json").read_text(), parse_float=F)
z, u = map(list, zip(*data["archive"]["obs"]))
z += data["current_estimates"]
u += [v*k for v, k in zip(z[-4:], data["relative_uncertainty_tenths_ppm"])]
j = data["apparatus_id"] - 1
assert j == 1 and u[j] == 160

# block equals scale * diag(S,T) in integers. Each of the four new
# uncertainties contributes a divisor 10^7, and correlations a divisor 100.
scale = 10**16
block = [[0]*20 for _ in range(20)]
for i in range(16):
    block[i][i] = u[i]**2*scale
for a, c, x in data["archive"]["links"]:
    h = x*scale*u[a-1]*u[c-1]
    assert h.denominator == 1
    block[a-1][c-1] = block[c-1][a-1] = int(h)
for a in range(16, 20):
    for c in range(16, 20):
        block[a][c] = u[a]*u[c]*data["correlation_hundredths"][a-16][c-16]


def det(matrix):
    """Bareiss integer elimination with nonzero leading minors."""
    p = 1
    A = [row[:] for row in matrix]
    for k in range(len(A)-1):
        q = A[k][k]
        assert q > 0
        for i in range(k+1, len(A)):
            for col in range(k+1, len(A)):
                n = q*A[i][col] - A[i][k]*A[k][col]
                A[i][col], rem = divmod(n, p)
                assert rem == 0
        p = q
    return A[-1][-1]


def quad(V, y):
    """Compute y' (V/scale)^-1 y from a bordered determinant."""
    sy = lcm(*(v.denominator for v in y))
    y = [int(v*sy) for v in y]
    border = [r+[v] for r, v in zip(V, y)] + [y+[0]]
    den = det(V)
    assert den > 0
    return -F(scale*det(border), den*sy**2)


def Q(V, vals):
    # Contrast each observation after the first against the first.
    indices = range(1, len(vals))
    C = [[V[i][k]-V[i][0]-V[0][k]+V[0][0] for k in indices] for i in indices]
    return quad(C, [x-vals[0] for x in vals[1:]])


A = [r[:16] for r in block[:16]]
T = [r[-4:] for r in block[-4:]]
qa = Q(A, z[:16])


def tail2(q):
    x = qa/q
    return (F(17,2)*x**7-F(15,2)*x**8)**2*x


def bound(m, R, K):
    old = quad(A, [v-m for v in z[:16]])
    new = quad(T, [v-m for v in z[16:]])
    e2 = (R*(z[j]-m)/u[j])**2
    g = (K-old)*(1-R**2)-new-e2
    return g, g*g-4*e2*new, tail2(K)-F(1,400)


def direct(b):
    C = [row[:] for row in block]
    for idx, v in enumerate(b):
        t = scale*v
        assert int(t) == t
        C[j][16+idx] = C[16+idx][j] = int(t)
    q = Q(C, z)
    r2 = 1-F(det(C), det(block))
    return q, r2, F(15,4)*(q/qa-1), tail2(q)


lo = F('0.507214001661683081')
hi = F('0.507214001661683082')
K = F('355.1213658690028242')
m = F('6674266.2425941')
a, c, d = bound(m, lo, K)
assert a > 55 and c > F('1.7e-14') and d > F('1.09e-20')
a, c, d = bound(m, hi, K+F('1e-15'))
assert a > 0 and c > 0
a, c, d = bound(F(6674266), F('.50721'), F('355.121'))
assert a > 55 and c > F('.113') and d+F(1,400) > F('.05000033')**2

b = list(map(F, ('7431.879185123771232', '2919.719589148678343',
                 '19396.840646746379026', '7503.311790864801726')))
q, r2, f, t = direct(b)
assert lo*lo < r2 < hi*hi-F('1.34e-19')
assert F('0.50721400166168308186698')**2 <= r2 < F('0.50721400166168308186699')**2
assert F('355.12136586900282437914723') <= q < F('355.12136586900282437914724')
assert F('3.05556827590659477626023') <= f < F('3.05556827590659477626024')
assert t < F(1,400)-F('5.5e-21')
q, r2, f, t = direct([-v for v in b])
assert F('.9266075')**2 < t < F('.9266085')**2
q, r2, f, t = direct([7432, 2920, 19397, 7503])
assert r2 < F('.50722')**2 and t < F(1,400)
q, r2, f, t = direct([0]*4)
assert r2 == 0 and F('.4863055975')**2 < t < F('.4863055985')**2
print('Integer determinant and contrast checks all passed.')
