"""Exact signs for the two finite forms in report.md. Python 3, no dependencies."""
from fractions import Fraction as Q
from itertools import zip_longest
from math import comb

N = 20
ALPHA = Q(9, 10)
ZERO = Q(0)
A = (Q(1), Q(-3, 5))
T = (Q(31, 80), Q(-1, 8), Q(-37, 80), Q(1, 5))
P = (Q(1), Q(2), Q(13))

# Polynomials are tuples of rational coefficients, lowest degree first.
def add(*fs):
    return tuple(sum(cs, ZERO) for cs in zip_longest(*fs, fillvalue=ZERO))


def scale(f, c):
    return tuple(c * a for a in f)


def mul(f, g):
    h = [ZERO] * (len(f) + len(g) - 1)
    for i, a in enumerate(f):
        if a:
            for j, b in enumerate(g):
                h[i+j] += a * b
    return tuple(h)


def moment(f, j=0):
    """Integral of f times x**j from 0 to 1."""
    return sum((a / (i+j+1) for i, a in enumerate(f)), ZERO)


def J(f):
    return (ZERO,) + tuple(a / (i+1) for i, a in enumerate(f))


def adjoint(f):
    g = J(f)
    return (sum(g, ZERO),) + scale(g[1:], -1)


def legendre(m):
    return tuple(Q((-1)**(m-j) * comb(m, j) * comb(m+j, j))
                 for j in range(m+1))


def tail(f):
    """Retain exactly the part orthogonal to powers 0 through N-1."""
    r = (ZERO,)
    for m in range(N, len(f)):
        L = legendre(m)
        r = add(r, scale(L, (2*m+1) * moment(mul(f, L))))
    if any(add(f, scale(r, -1))[N:]) or any(moment(r, j) for j in range(N)):
        raise ArithmeticError("Failed orthogonal splitting")
    return r


def residual(i, s):
    f = (ZERO,) * i + (Q(1),)
    return add(mul(mul(mul(A, A), A), f),
               scale(adjoint(mul(T, J(f))), s*s),
               scale(adjoint(adjoint(mul(A, J(J(f))))), -16*s*s))


def forms(s):
    if not (0 < s <= 20 and isinstance(s, Q)):
        raise ValueError(s)
    r = [residual(i, s) for i in range(N)]
    h = [tail(f) for f in r]
    G = [[moment(f, j) for j in range(N)] for f in r]
    B = [[G[i][j] - moment(mul(P, mul(h[i], h[j]))) / ALPHA
          for j in range(N)] for i in range(N)]
    return G, B


def negative_pivots(form):
    """Symmetric elimination, retaining only the upper triangle after each step."""
    M = [row[:] for row in form]
    for i in range(N):
        for j in range(N):
            if M[i][j] != M[j][i] or not isinstance(M[i][j], Q):
                raise ArithmeticError("Expected a rational symmetric matrix")
    negatives = []
    for i in range(N):
        p = M[i][i]
        if p == 0:
            raise ArithmeticError("Zero pivot")
        if p < 0:
            negatives.append(i)
        for j in range(i+1, N):
            c = M[i][j] / p
            for k in range(j, N):
                M[j][k] -= c * M[i][k]
    return negatives


def main():
    delta = Q(16 * 20**2, ((2*N-1)*(2*N-3))**2)
    if delta > (1-ALPHA) * Q(2, 5)**3:
        raise ArithmeticError("Insufficient tail bound")
    print("N =", N, "delta =", delta, "alpha =", ALPHA)
    print("speed | negative G pivots | negative B pivots (0-based)")
    for label, expected in [
        ("1.033632282409", 0),
        ("1.033632282410", 1),
        ("5.680851854246", 1),
        ("5.680851854247", 2),
        ("20", 2),
    ]:
        g, b = map(negative_pivots, forms(Q(label)))
        print(label, "|", g, "|", b)
        if len(g) != expected or len(b) != expected:
            raise ArithmeticError("Inertia mismatch")
    print("All pivots are nonzero. All five inertia checks passed.")


if __name__ == "__main__":
    main()
