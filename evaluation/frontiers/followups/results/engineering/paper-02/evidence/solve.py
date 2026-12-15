"""Exact sign checks for the two bounding matrices. Python 3.8+."""
from fractions import Fraction as F
from math import comb

if not __debug__:
    raise RuntimeError("Run without -O so that all checks are active")


def legendre(i):
    # Shifted Legendre polynomial, coefficients in ascending powers.
    return [(-1)**(i-k)*comb(i, k)*comb(i+k, k) for k in range(i+1)]


def primitive(p):
    return [0] + [F(c, k+1) for k, c in enumerate(p)]


def gram(polys, weight):
    # mu[k] = integral of weight(x) x^k. No truncation of matrix entries.
    order = max(map(len, polys))
    mu = [sum(F(c, j+k+1) for j, c in enumerate(weight))
          for k in range(2*order-1)]
    rows = [[sum(c*mu[j+k] for j, c in enumerate(p))
             for k in range(order)] for p in polys]
    G = [[sum(c*row[k] for k, c in enumerate(p))
          for p in polys] for row in rows]
    assert G == [list(r) for r in zip(*G)]
    return G


def eliminate(matrix, steps):
    """Exact symmetric elimination. Return pivots and remaining Schur block."""
    W = [row[:] for row in matrix]
    n = len(W)
    pivots = []
    for k in range(steps):
        d = W[k][k]
        assert isinstance(d, F) and d != 0
        pivots.append(d)
        for i in range(k+1, n):
            factor = W[i][k]/d
            for j in range(k+1, n):
                W[i][j] -= factor*W[k][j]
    return pivots, [row[steps:] for row in W[steps:]]


def signs(W):
    pivots, _ = eliminate(W, len(W))
    return tuple(k for k, d in enumerate(pivots) if d < 0)


def setup(n):
    c = F(8, 125)
    P = [legendre(i) for i in range(n+5)]
    JP = [primitive(p) for p in P]
    JJP = [primitive(p) for p in JP]
    A = gram(P[:n], [1, F(-9, 5), F(27, 25), F(-27, 125)])
    tension = gram(JP, [F(31, 80), F(-1, 8), F(-37, 80), F(1, 5)])
    mass = gram(JJP, [1, F(-3, 5)])
    D = [[t-16*m for t, m in zip(rt, rm)] for rt, rm in zip(tension, mass)]
    assert all(not v or abs(i-j) <= 5 for i, row in enumerate(D)
               for j, v in enumerate(row))
    B = [row[:] for row in A]
    for i in range(n):
        B[i][i] -= c/(2*i+1)
    pivots, H = eliminate(B, n-3)
    assert min(pivots) > 0
    R = [[sum((2*k+1)*D[i][k]*D[j][k] for k in range(n, n+5))
          for j in range(n)] for i in range(n)]

    def test(speed):
        t = F(speed)**2
        delta = c - 16*t/((2*n-1)*(2*n-3))**2
        assert delta > 0
        U = [[A[i][j] + t*D[i][j] for j in range(n)] for i in range(n)]
        L = [[U[i][j] - t*t/delta*R[i][j] for j in range(n)] for i in range(n)]
        for i in range(3):
            for j in range(3):
                L[n-3+i][n-3+j] -= H[i][j]
        return signs(U), signs(L)

    return test


if __name__ == "__main__":
    print("n   speed            negative pivots in U and L (zero-based)")
    coarse = setup(10)("20")
    print(10, "20", *coarse)
    assert tuple(map(len, coarse)) == (2, 4)
    check = setup(20)
    for s, expected in [
        ("1.033632282409", ()),
        ("1.033632282410", (12,)),
        ("5.680851854246", (0,)),
        ("5.680851854247", (0, 17)),
        ("20", (0, 1)),
    ]:
        pair = check(s)
        print(20, s, *pair)
        assert pair == (expected, expected)
    print("All exact pivot checks passed.")
