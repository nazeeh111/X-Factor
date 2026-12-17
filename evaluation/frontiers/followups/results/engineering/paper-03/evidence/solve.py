"""Exact continuum crossing certificate. Requires only Python 3."""
from fractions import Fraction as F

# Polynomials stored in ascending powers.
a = [F(1), -F(3, 5)]
m = F(2, 5)**3
W = [1-m, -F(9, 5), F(27, 25), -F(27, 125)]
T = [F(31, 80), -F(1, 8), -F(37, 80), F(1, 5)]


def check(condition):
    if not condition:
        raise ArithmeticError("certificate check failed")


def gram(w, n):
    moment = [sum(b/(j+i+1) for j, b in enumerate(w)) for i in range(2*n-1)]
    return [moment[i:i+n] for i in range(n)]


def eliminate(matrix, k):
    """Congruently diagonalize the first k entries, returning the trailing
    Schur complement (as a full array whose leading rows are ignored)."""
    n = len(matrix)
    M = [row[:] for row in matrix]
    signs = []
    for i in range(k):
        pivot = M[i][i]
        check(isinstance(pivot, F) and pivot != 0)
        signs.append('-' if pivot < 0 else '+')
        for j in range(i+1, n):
            ratio = M[i][j]/pivot
            for h in range(j, n):
                M[j][h] -= ratio*M[i][h]
                M[h][j] = M[j][h]
    return ''.join(signs), M


def component(w, N, order, degree):
    """Gram of J^order x^i and Gram after removing its projection on
    degrees 0..degree, both with weight w."""
    G = gram(w, N+order)
    signs, S = eliminate(G, degree+1)
    check('-' not in signs)
    factor = [F(1)]*N
    for i in range(N):
        for t in range(1, order+1):
            factor[i] /= i+t

    def extract(A, skip):
        return [[factor[i]*factor[j]*A[i+order][j+order]
                 if min(i, j)+order >= skip else F(0)
                 for j in range(N)] for i in range(N)]
    return extract(G, 0), extract(S, degree+1)


def forms(N):
    check(N >= 5)
    d = F(1, (2*N-1)*(2*N-3))
    check(m > 12800*d*d)
    K, E = component(W, N, 0, N-4)
    H, V = component(T, N, 1, N-5)
    M, Z = component(a, N, 2, N-4)
    def build(lower):
        def entry(i, j):
            const = m/(i+j+1) + K[i][j]
            slope = H[i][j] - 16*M[i][j]
            if lower:
                const -= E[i][j]
                slope -= V[i][j] + 16*Z[i][j]
            return const, slope
        return [[entry(i,j) for j in range(N)] for i in range(N)]
    return build(False), build(True)


def pivots(form, speed):
    t = F(speed)**2
    Q = [[b+t*c for b,c in row] for row in form]
    return eliminate(Q, len(Q))[0]


if __name__ == "__main__":
    N = 20
    trial, lower = forms(N)
    print("N =", N)
    print("tail coefficient =", m-F(12800, ((2*N-1)*(2*N-3))**2))
    endpoints = [
        ("1.033632282409", 0),
        ("1.033632282410", 1),
        ("5.680851854246", 1),
        ("5.680851854247", 2),
        ("20", 2),
    ]
    print("speed   trial pivots   lower pivots   crossing count")
    for speed, expected in endpoints:
        u = pivots(trial, speed)
        l = pivots(lower, speed)
        check(u.count('-') == l.count('-') == expected)
        print(speed, u, l, expected)
    for i in (0, 2):
        check(F(endpoints[i+1][0])-F(endpoints[i][0]) == F(1,10**12))
    check(0 < F(endpoints[0][0]) < F(endpoints[2][0])-F(1,10**12))
    check(F(endpoints[3][0]) < 20)

    # A coarser, degree-15 trial space is inconclusive at this endpoint.
    u14, l14 = forms(14)
    s = endpoints[3][0]
    i = pivots(u14, s).count('-')
    j = pivots(l14, s).count('-')
    check((i, j) == (1, 2))
    print("N = 14 at", s, "trial and lower indices", i, j, "(inconclusive)")
