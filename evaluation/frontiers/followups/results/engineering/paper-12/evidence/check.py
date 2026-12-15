"""Exact certificate for the weak-form beam problem. Python standard library."""
from fractions import Fraction as F
from itertools import zip_longest

# Coefficients in ascending powers of t. All numbers are integers or fractions.
def add(*polys):
    return [sum(row) for row in zip_longest(*polys, fillvalue=0)]

def scale(c, p):
    return [c * x for x in p]

def mul(p, q):
    r = [0] * (len(p) + len(q) - 1)
    for j, x in enumerate(p):
        for k, y in enumerate(q):
            r[j + k] += x * y
    return r

def D(p):
    return [k * p[k] for k in range(1, len(p))]

def J(p):
    return [0] + [F(c, k + 1) for k, c in enumerate(p)]

def inner(p, q):
    return sum(J(mul(p, q)))

def residual(r):
    # Subtract the L2 projection on span(1,t), via its inverse Gram matrix.
    b, c = inner(r, [1]), inner(r, [0, 1])
    z = add(r, [-4*b + 6*c, 6*b - 12*c])
    if inner(z, [1]) or inner(z, [0, 1]):
        raise ArithmeticError("affine projection")
    return z

# Hermite DOFs are left value, left t-slope, right value, right t-slope.
P = [[1, 0, -3, 2], [0, 1, -2, 1], [0, 0, 3, -2], [0, 0, -1, 1]]
V = [D(p) for p in P]
W = [D(v) for v in V]

def matrices(N, s):
    h = F(1, N)
    b, c = s*s*h*h, -16*s*s*h**4
    H, L = ([[0]*(2*N) for _ in range(2*N)] for _ in range(2))
    for i in range(N):
        x = [i*h, h]
        xx = mul(x, x)
        a = add([1], scale(F(-3, 5), x))
        a3 = mul(mul(a, a), a)
        T = add([F(31, 80)], scale(F(-1, 8), x), scale(F(-37, 80), xx),
                scale(F(1, 5), mul(xx, x)))
        gamma = sum(a)**3 + c*a[0]/12
        if gamma <= 0:
            raise ArithmeticError("bubble bound")
        A = [mul(a3, w) for w in W]
        B = [scale(b, mul(T, v)) for v in V]
        C = [scale(c, mul(a, p)) for p in P]
        R = [residual(add(A[j], scale(-1, J(B[j])), J(J(C[j]))))
             for j in range(4)]
        for j in range(4):
            row = 2*i + j - 2    # omit both clamped DOFs
            if row < 0:
                continue
            for k in range(j, 4):
                col = 2*i + k - 2
                q = inner(A[j], W[k]) + inner(B[j], V[k]) + inner(C[j], P[k])
                H[row][col] += q
                L[row][col] += q - inner(R[j], R[k])/gamma
    return H, L  # only the upper triangles are used

def negative_pivots(M):
    # Symmetric scalar elimination on the stored upper triangle.
    negatives = []
    for k in range(len(M)):
        pivot = M[k][k]
        if pivot == 0:
            raise ArithmeticError("zero pivot")
        if pivot < 0:
            negatives.append(k + 1)
        active = [i for i in range(k+1, len(M)) if M[k][i]]
        for u, i in enumerate(active):
            factor = M[k][i]/pivot
            for j in active[u:]:
                M[i][j] -= factor*M[k][j]
    return negatives

def counts(N, speed):
    return tuple(negative_pivots(M) for M in matrices(N, F(speed)))

# Decimal strings parse as exact rationals, never as binary floats.
cases = [
    (8,  "1.0336",   [],       []),
    (8,  "1.0337",   [16],     [16]),
    (8,  "5.6805",   [14],     [14]),
    (8,  "5.6813",   [14, 16], [14, 16]),
    (8,  "20",       [9, 15],  [9, 13]),
    (32, "1.033632", [],       []),
    (32, "1.033633", [64],     [64]),
    (32, "5.680851", [56],     [56]),
    (32, "5.680854", [56, 64], [56, 64]),
    (32, "20",       [40, 63], [40, 63]),
]

if __name__ == "__main__":
    print("N   s         negative pivots of H and L (1-based)")
    for N, s, hpiv, lpiv in cases:
        Hneg, Lneg = counts(N, s)
        print(f"{N:2}  {s:8}  {Hneg!s:10}  {Lneg!s:10}")
        if (Hneg, Lneg) != (hpiv, lpiv):
            raise ArithmeticError("pivot list mismatch")
    # An intentionally inconclusive test discussed in the report.
    if counts(8, "5.681") != ([14], [14, 16]):
        raise ArithmeticError("coarse bound mismatch")
