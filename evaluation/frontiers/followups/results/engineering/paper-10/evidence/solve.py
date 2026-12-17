"""Exact tests for the two crossing intervals. Python 3.9+ standard library."""
from fractions import Fraction as F
from math import comb

N = 26                           # number of low curvature coefficients
m = N - 3                        # number of auxiliary coefficients
d = N + 5                        # number of curvature coefficients retained
delta = F(1, 32)
epsilon = F(16 * 20**2, ((2*N-1)*(2*N-3))**2)
samples = [
    ("1.033632282409018", 0),
    ("1.033632282409019", 1),
    ("5.680851854246942", 1),
    ("5.680851854246943", 2),
    ("20",                2),
]


def require(test):
    if not test:
        raise ArithmeticError("certificate check failed")


# Coefficients in ascending powers of x.
def legendre(n):
    return [(-1)**(n-i)*comb(n, i)*comb(n+i, i) for i in range(n+1)]


def primitive(p):
    return [0] + [F(c, i+1) for i, c in enumerate(p)]


def gram(weight, basis):
    # First integrate x^k times the weight, then multiply on each side.
    size = max(map(len, basis))
    mu = [sum(F(c, k+i+1) for i, c in enumerate(weight))
          for k in range(2*size-1)]
    cols = [[sum(c*mu[k+i] for i, c in enumerate(p))
             for k in range(size)] for p in basis]
    return [[sum(c*col[i] for i, c in enumerate(p))
             for col in cols] for p in basis]


def negative_pivots(matrix):
    """Congruence elimination. Return the 1-based indices of negative pivots."""
    n = len(matrix)
    h = [row[:] for row in matrix]
    require(all(len(row) == n for row in h))
    require(all(h[i][j] == h[j][i] for i in range(n) for j in range(i)))
    neg = []
    for k in range(n):
        p = h[k][k]
        require(isinstance(p, F) and p != 0)
        if p < 0:
            neg.append(k + 1)
        # Subtract the outer product divided by p. Only upper triangle is used.
        for i in range(k+1, n):
            if h[k][i]:
                mult = h[k][i] / p
                for j in range(i, n):
                    h[i][j] -= mult*h[k][j]
    return neg


def main():
    require(0 < epsilon < delta < F(2, 5)**3)
    a = [1, F(-3, 5)]
    a3 = [1, F(-9, 5), F(27, 25), F(-27, 125)]
    tension = [F(31, 80), F(-1, 8), F(-37, 80), F(1, 5)]
    L = [legendre(i) for i in range(d)]
    V = [primitive(p) for p in L]
    U = [primitive(p) for p in V]
    D = gram([1], L)
    A = gram(a3, L)
    G = gram(tension, V)
    W = gram(a, U)
    for i in range(d):
        for j in range(d):
            require(D[i][j] == (F(1, 2*i+1) if i == j else 0))
            if abs(i-j) > 3:
                require(A[i][j] == 0)
            if abs(i-j) > 5:
                require(G[i][j] == W[i][j] == 0)
    # Example of the failure of a cruder comparison at zero speed (see report).
    crude = A[21][21] + 6*A[21][22] + 9*F(8, 125)*D[22][22]
    require(crude == F(-1758771, 207152500))
    speeds = [F(label) for label, _ in samples]
    require(0 < speeds[0] < speeds[1] < speeds[2] < speeds[3] < speeds[4] == 20)
    require(speeds[1]-speeds[0] == speeds[3]-speeds[2] == F(1, 10**15))
    B = [[A[i][j] - delta*D[i][j] for j in range(d)] for i in range(m)]
    require(all(not x for row in B for x in row[N:]))
    print("N =", N, "  m =", m, "  delta =", delta, "  epsilon =", epsilon)
    print("Negative pivot indices (1-based). M additionally has pivots 1 through m negative.")
    for label, expected in samples:
        s = F(label)
        E = [[s*s*(G[i][j]-16*W[i][j]) for j in range(d)] for i in range(d)]
        R = [[A[i][j]+E[i][j] for j in range(N)] for i in range(N)]
        # M order is the auxiliary p, the low z, then the five tail modes v.
        M = [[-x for x in row[:m]] + row for row in B]
        for i in range(d):
            row = [B[k][i] for k in range(m)]
            for j in range(d):
                if min(i, j) < N:
                    row.append(delta*D[i][j] + E[i][j])
                else:
                    row.append((delta-epsilon)*D[i][j])
            M.append(row)
        neg_R = negative_pivots(R)
        neg_M = negative_pivots(M)
        require(neg_M[:m] == list(range(1, m+1)))
        require(len(neg_R) == expected == len(neg_M)-m)
        print(label, "  R", neg_R, "  M after m", neg_M[m:], "  count", expected)
    print("All pivots nonzero. All counts certified.")


if __name__ == "__main__":
    main()
