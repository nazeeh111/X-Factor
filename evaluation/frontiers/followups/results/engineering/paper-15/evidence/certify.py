"""Rational bounds for the crossing count in a monomial curvature basis."""
from fractions import Fraction as Q
from math import comb

m = Q(8, 125)
delta = Q(1, 20)
speeds = ("1.033632282409", "1.033632282410",
          "5.680851854246", "5.680851854247", "20")
expected = ((), (13,), (1,), (1, 18), (1, 2))


def moment(coefficients, denominator, k):
    """Integral of x**k times the specified polynomial."""
    return sum(Q(c, denominator * (j + k + 1))
               for j, c in enumerate(coefficients))


def A(i, j):
    return moment([125, -225, 135, -27], 125, i + j)


def H(i, j):
    """G - 16 M on the curvatures x**i and x**j."""
    g = moment([31, -10, -37, 16], 80, i + j + 2)
    w = moment([5, -3], 5, i + j + 4)
    return (g - 16*w/((i+2)*(j+2))) / ((i+1)*(j+1))


def C(i, k):
    """H(x**i, L_k), via the shifted Legendre coefficients."""
    return sum((-1)**(k-j) * comb(k, j) * comb(k+j, j) * H(i, j)
               for j in range(k+1))


def eliminate(B, count):
    """Return one-based negative pivot indices and the remaining Schur block."""
    negative = []
    for k in range(1, count+1):
        d = B[0][0]
        if not d:
            raise ArithmeticError(f"Zero pivot at {k}")
        if d < 0:
            negative.append(k)
        tail = range(1, len(B))
        B = [[B[i][j] - B[i][0]*B[0][j]/d for j in tail] for i in tail]
    return tuple(negative), B


def certify(n):
    ids = range(n)
    b = n - 3
    assert m - Q(16*20**2, ((2*n-1)*(2*n-3))**2) >= delta

    def matrix(f):
        return [[f(i, j) for j in ids] for i in ids]

    # Lost energy after projection for the weight r = a**3 - m.
    R = matrix(lambda i, j: A(i, j) - m/(i+j+1))
    negative, S = eliminate(R, b)
    assert not negative
    loss = matrix(lambda i, j: S[i-b][j-b] if min(i, j) >= b else 0)

    # Gram matrix for (1-P) H, with the dual norm of each tail coordinate.
    ks = range(n, n+5)
    c = [[C(i, k) for k in ks] for i in ids]
    assert all(c[i][k-n] == 0 for i in ids for k in ks if k > i+5)
    E = matrix(lambda i, j: sum((2*k+1)*c[i][k-n]*c[j][k-n] for k in ks))

    print(f"n={n}   s   negative pivots of L   negative pivots of U")
    for s, wanted in zip(speeds, expected):
        z = Q(s)**2
        U = matrix(lambda i, j: A(i, j) + z*H(i, j))
        L = matrix(lambda i, j: U[i][j] - loss[i][j] - z**2*E[i][j]/delta)
        lower = eliminate(L, n)[0]
        upper = eliminate(U, n)[0]
        print(s, lower, upper)
        if n == 20:
            assert lower == upper == wanted


if __name__ == "__main__":
    # Separate two-dimensional trial at s=10.
    f, g, h = [A(i,j) + 100*H(i,j) for i,j in ((0,0), (0,1), (1,1))]
    print("At 10: F00, F01, F11, determinant", f, g, h, f*h-g*g)
    assert f < 0 < f*h-g*g
    certify(16)  # diagnostic only
    certify(20)
