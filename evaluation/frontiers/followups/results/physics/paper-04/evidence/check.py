"""Exact certificate. Run from the directory containing support/ and evidence/."""
from fractions import Fraction as R
from math import isqrt
from pathlib import Path
import json

if not __debug__:
    raise RuntimeError("Enable assertions to run the certificate")


def inputs():
    data = json.loads(Path("support/observations.json").read_text(), parse_float=R)
    x, sig = map(list, zip(*data["archive"]["obs"]))
    y = data["current_estimates"]
    j = data["apparatus_id"] - 1
    assert (len(x), len(y), j, sig[j]) == (16, 4, 1, 160)
    S = [[0]*16 for _ in x]
    for i in range(16):
        S[i][i] = sig[i]**2
    for h, k, corr in data["archive"]["links"]:
        i, l = h-1, k-1
        S[i][l] = S[l][i] = corr*sig[i]*sig[l]
    assert all(S[j][i] == 0 for i in range(16) if i != j)
    t = [R(v*u, 10**7) for v, u in zip(y, data["relative_uncertainty_tenths_ppm"])]
    T = [[t[i]*t[k]*c/100 for k, c in enumerate(row)]
         for i, row in enumerate(data["correlation_hundredths"])]
    return x, S, j, sig[j], y, T, t


def inverse(V):
    # Gauss-Jordan. Successive pivots are leading determinant ratios.
    n = len(V)
    assert V == [list(row) for row in zip(*V)]
    mat = [list(map(R, row)) + [R(i == k) for k in range(n)]
           for i, row in enumerate(V)]
    for i in range(n):
        pivot = mat[i][i]
        assert pivot > 0
        mat[i] = [a/pivot for a in mat[i]]
        for k in range(n):
            if k != i and mat[k][i]:
                c = mat[k][i]
                mat[k] = [a-c*b for a, b in zip(mat[k], mat[i])]
    return [row[n:] for row in mat]


def product(v, W, w):
    return sum(v[i]*W[i][k]*w[k] for i in range(len(v)) for k in range(len(w)))


def fit(v, W):
    ones = [1]*len(v)
    a = product(ones, W, ones)
    m = product(ones, W, v) / a
    z = [t-m for t in v]
    return a, m, product(z, W, z)


def fixed(i, digits):
    base = 10**digits
    return f"{i//base}.{i%base:0{digits}d}"


def bracket(x, digits=17, root=False):
    # For x >= 0, floor(sqrt(x)) = isqrt(floor(x)).
    assert x >= 0
    scale = 10**digits
    k = isqrt((x*scale**2)//1) if root else (x*scale)//1
    return "["+fixed(k, digits)+", "+fixed(k+1, digits)+"]"


def main():
    x, S, j, s, y, T, t = inputs()
    U, W = inverse(S), inverse(T)
    A, X, QA = fit(x, U)
    B, Y, P = fit(y, W)
    print("A, X, QA", bracket(A, 21), bracket(X), bracket(QA))
    print("B, Y, P", bracket(B, 21), bracket(Y), bracket(P))
    assert A > 0 and B > 0 and P > 0 and QA > 0

    # Extra inequalities for the exact optimizer characterization.
    c = max(y)
    assert Y < c < X < x[j] and 0 < x[j]-c < 10*s
    assert A*(X-c) > R(19, 100)
    for a in (c, x[j]):
        n2 = P+B*(a-Y)**2
        deriv2 = (s*B*(a-Y))**2/n2
        print("a", a, "N(a)", bracket(n2, root=True), "s N'(a)", bracket(deriv2, root=True))
        if a == c:
            assert n2 < 36 and deriv2 < R(3, 5)**2
        else:
            assert deriv2 > 1

    def full(b):
        # Direct GLS from the full 20 by 20 matrix, independent of the envelope.
        C = [b if i == j else [0]*4 for i in range(16)]
        V = [row+column for row, column in zip(S, C)]
        V += [list(column)+row for column, row in zip(zip(*C), T)]
        return fit(x+y, inverse(V))[-1]

    def tail2(q):
        assert q >= QA
        u = QA/q
        return u**15*((17-15*u)/2)**2

    def display(label, q):
        print(label, "Q", bracket(q), "F", bracket(15*(q-QA)/(4*QA)),
              "p", bracket(tail2(q), root=True))

    base = full([0]*4)
    display("No cross-covariance", base)
    assert base == QA+P+A*B*(X-Y)**2/(A+B)
    assert tail2(base) > R(1, 400)

    f0, f1 = R("3.05556827590659477"), R("3.05556827590659478")
    assert tail2(QA*(1+4*f0/15)) > R(1, 400) > tail2(QA*(1+4*f1/15))

    # Lower bound over the ball. K is an outward bound on N(m).
    L, H = R("0.507214001661"), R("0.507214001662")
    assert 0 < L < H < 1 and H-L == R(1, 10**12)
    m, K = R("6674266.242594"), R("6.816571179384930192")
    z = [v-m for v in y]
    n2 = product(z, W, z)
    assert n2 == P+B*(m-Y)**2
    print("N(m)", bracket(n2, 21, root=True))
    assert K > 0 and n2 < K*K
    upper = QA + A*(m-X)**2 + (K+L*abs(x[j]-m)/s)**2/(1-L**2)
    display("Upper Q for r <= L", upper)
    assert tail2(upper) > R("0.05000000000028")**2 > R(1, 400)

    # Explicit witness, rounded up in each coordinate from the numerical search.
    b = list(map(R, ["7431.87918513", "2919.71958915", "19396.84064675", "7503.31179087"]))
    r2 = product(b, W, b)/s**2
    print("r(b)", bracket(r2, 19, root=True), "r(b)^2", bracket(r2, 19))
    print("correlations", *[bracket(b[i]/(s*t[i]), 11) for i in range(4)])
    exact = full(b)
    display("Witness", exact)
    assert L**2 < R("0.5072140016618348802")**2 < r2
    assert r2 < R("0.5072140016618348803")**2 < H**2
    assert tail2(exact) < R("0.04999999999994")**2 < R(1, 400)

    # Reversing direction keeps the radius. Integer rounding gives a wider margin.
    other = full([-v for v in b])
    display("Reversed", other)
    assert tail2(other) > R("0.9266")**2
    simple = [7432, 2920, 19397, 7503]
    simple2 = product(simple, W, simple)/s**2
    print("r(integer vector)", bracket(simple2, root=True))
    simple_q = full(simple)
    display("Integer vector", simple_q)
    assert L**2 < simple2 < R("0.507219")**2
    assert tail2(simple_q) < R("0.049999")**2
    print("Certified 0.507214001661 < minimum radius < 0.507214001662.")


if __name__ == "__main__":
    main()
