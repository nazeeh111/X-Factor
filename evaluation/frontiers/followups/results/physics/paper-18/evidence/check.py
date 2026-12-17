"""Rational certificate for support/observations.json. Run from the desk root."""
import json
from fractions import Fraction as R
from math import isqrt
from pathlib import Path


def require(condition, label):
    if not condition:
        raise ArithmeticError(label)


def inputs(path="support/observations.json"):
    data = json.loads(Path(path).read_text(), parse_float=R)
    old = data["archive"]
    x = [R(t) for t, _ in old["obs"]]
    sx = [R(s) for _, s in old["obs"]]
    j = data["apparatus_id"] - 1
    S = [[s*s if i == k else R(0) for k in range(len(x))]
         for i, s in enumerate(sx)]
    for i, k, rho in old["links"]:
        S[i-1][k-1] = S[k-1][i-1] = sx[i-1]*sx[k-1]*rho
    y = [R(t) for t in data["current_estimates"]]
    sy = [v*k/10**7 for v, k in zip(y, data["relative_uncertainty_tenths_ppm"])]
    T = [[sy[i]*sy[k]*c/100 for k, c in enumerate(row)]
         for i, row in enumerate(data["correlation_hundredths"])]
    require((len(x), len(y), j) == (16, 4, 1), "archive dimensions or apparatus")
    require(all(S[j][k] == 0 for k in range(len(x)) if k != j), "archive links")
    return x, S, j, sx[j], y, T, sy


def moments(z, V):
    """Return z'Pz, z'P1, 1'P1 where P=V^-1, also checking V positive definite."""
    n = len(z)
    require(len(V) == n and all(len(row) == n for row in V), "matrix shape")
    require(all(V[i][k] == V[k][i] for i in range(n) for k in range(i)), "symmetry")
    # Schur complement of V in [V X; X' 0], X = [z, 1].
    a = [list(map(R, row)) + [R(v), R(1)] for row, v in zip(V, z)]
    a += [list(map(R, z)) + [R(0), R(0)], [R(1)]*n + [R(0), R(0)]]
    for k in range(n):
        pivot = a[k][k]
        require(pivot > 0, "nonpositive covariance pivot")
        for i in range(k+1, n+2):
            factor = a[i][k]/pivot
            if factor:
                for t in range(k+1, n+2):
                    a[i][t] -= factor*a[k][t]
    return -a[n][n], -a[n][n+1], -a[n+1][n+1]


def fit(z, V):
    p, d, w = moments(z, V)
    return w, d/w, p - d*d/w


def loss(coeff, mu):
    w, m, q = coeff
    return q + w*(mu-m)**2


def joint(S, j, b, T):
    C = [b if i == j else [R(0)]*len(b) for i in range(len(S))]
    return [row + c for row, c in zip(S, C)] + [
        list(c) + row for row, c in zip(T, zip(*C))]


def without(x, S, j):
    return (x[:j] + x[j+1:],
            [row[:j] + row[j+1:] for i, row in enumerate(S) if i != j])


def tail2(qa, q, nu=15):
    require(q >= qa > 0, "tail domain")
    z = qa/q
    return z**nu*(nu+2 - nu*z)**2/4


def floor_scaled(value, digits, root=False):
    m = 10**digits
    require(value >= 0, "nonnegative display")
    return isqrt((m*m*value.numerator)//value.denominator) if root else (
        (m*value.numerator)//value.denominator)


def bounds(value, digits=20, root=False):
    k = floor_scaled(value, digits, root)
    m = 10**digits
    def fmt(n):
        return str(n//m) + "." + str(n % m).zfill(digits)
    return "[" + fmt(k) + ", " + fmt(k+1) + ")"


def show_test(label, qa, q, nu=15):
    print(label)
    print("  Q_archive", bounds(qa))
    print("  Q", bounds(q))
    print("  F", bounds(nu*(q-qa)/(4*qa)))
    print("  p", bounds(tail2(qa, q, nu), root=True))


# The decimals below are exact inputs to the certificate.
L = R("0.507214001661683")
U = R("0.507214001661684")
MU = R("6674266.242594094949")
H_UP = R("6.816571179840476")
WITNESS = list(map(R, (
    "7431.879185123783220",
    "2919.719589148683052",
    "19396.840646746410313",
    "7503.311790864813829",
)))


def check():
    x, S, j, s, y, T, sy = inputs()
    archive = fit(x, S)
    qa = archive[2]
    xo, So = without(x, S, j)
    old_rest = fit(xo, So)
    current = fit(y, T)
    print("New standard uncertainties", *(bounds(t, 7) for t in sy))
    for label, coeff in [("Archive", archive), ("Other old", old_rest), ("Current", current)]:
        print(label, "weight, mean, minimum Q", *(bounds(t) for t in coeff))
    # Optional saddle-point checks for the analytic characterization.
    w, m, qmin = current
    require(qmin > 0 and max(old_rest[1], m) < x[j], "locations")
    slope = w*(x[j]-m)
    corner2 = loss(current, x[j])/(s*s)
    require(slope*slope > corner2, "left derivative at apparatus")
    print("Corner slope, comparison", bounds(slope), bounds(corner2, root=True))

    zeros = [R(0)]*len(y)
    q_ind = fit(x+y, joint(S, j, zeros, T))[2]
    q_drop = fit(xo+y, joint(So, None, zeros, T))[2]
    show_test("Zero cross-covariance", qa, q_ind)
    show_test("Apparatus omitted (control only)", old_rest[2], q_drop, 14)

    # Global exclusion certificate at a SINGLE fixed mean.
    require(0 < L < U < 1 and U-L == R(1, 10**15), "radius endpoints")
    a = (x[j]-MU)/s
    H = loss(current, MU)
    O = loss(old_rest, MU)
    print("a, O, H, sqrt(H)", bounds(a), bounds(O), bounds(H), bounds(H, root=True))
    require(H_UP > 0 and H_UP**2 >= H, "square-root bound")
    require(loss(archive, MU) == O+a*a, "row split")
    for radius in [L, R("0.50721")]:
        cap = O + H + (abs(a)+radius*H_UP)**2/(1-radius*radius)
        show_test("Uniform Q and F ceilings, p floor for R = " + str(radius), qa, cap)
        require(tail2(qa, cap) > R(1, 400), "p floor must exceed 0.05")

    # Full 20-by-20 fits, independent of the fixed-mean upper bound.
    def verify_witness(b, limit, label):
        r2 = moments(b, T)[0]/(s*s)
        require(L*L < r2 < limit**2 < 1, "witness radius")
        V = joint(S, j, b, T)
        _, mu, q = fit(x+y, V)
        print(label)
        print("  r", bounds(r2, root=True))
        print("  correlations", *(bounds(v/(s*t), 10) for v,t in zip(b, sy)))
        print("  fitted mean", bounds(mu))
        show_test("  joint test", qa, q)
        require(tail2(qa, q) < R(1, 400), "witness must cross 5%")

    verify_witness(WITNESS, U, "Tight witness")
    verify_witness([R(7432), R(2920), R(19397), R(7503)], R("0.507219"),
                   "Integer witness")
    # The same radius alone need not produce a crossing.
    q_flip = fit(x+y, joint(S, j, [-v for v in WITNESS], T))[2]
    show_test("Tight vector with all signs reversed", qa, q_flip)
    require(tail2(qa, q_flip) > R(9, 10)**2, "sign reversal control")
    print("All rational checks passed.")


if __name__ == "__main__":
    check()
