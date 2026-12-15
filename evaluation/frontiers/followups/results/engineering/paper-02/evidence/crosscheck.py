"""Independent finite-arithmetic check using Legendre recurrences and integers."""
from fractions import Fraction as Q
from math import gcd

if not __debug__:
    raise RuntimeError("Run without -O")


def combine(*terms):
    out = {}
    for a, vector in terms:
        for k, b in vector.items():
            out[k] = out.get(k, 0) + a*b
    return out


def x(vector):
    out = {}
    for i, a in vector.items():
        out[i] = out.get(i, 0) + Q(a, 2)
        out[i+1] = out.get(i+1, 0) + a*Q(i+1, 4*i+2)
        if i:
            out[i-1] = out.get(i-1, 0) + a*Q(i, 4*i+2)
    return out


def J(vector):
    out = {}
    for i, a in vector.items():
        h = Q(a, 4*i+2)
        out[i+1] = out.get(i+1, 0) + h
        if i:
            out[i-1] = out.get(i-1, 0) - h
        else:
            out[0] = out.get(0, 0) + h
    return out


def taper(p):
    return combine((1, p), (Q(-3, 5), x(p)))


def tension(p):
    # Multiply by the integral from x to 1 of (hub+y)(1-slope*y).
    hub, slope = Q(1, 8), Q(3, 5)
    a, b, c = hub, (1-slope*hub)/2, -slope/3
    X = x(p)
    Y = x(X)
    return combine((a+b+c, p), (-a, X), (-b, Y), (-c, x(Y)))


def inner(p, q):
    return sum(Q(a*q.get(i, 0), 2*i+1) for i, a in p.items())


def negatives(W):
    """Clear denominators, then use an integer multiple of each Schur block."""
    assert W == [list(row) for row in zip(*W)]
    scale = 1
    for row in W:
        for v in row:
            scale *= v.denominator // gcd(scale, v.denominator)
    Z = [[v.numerator*(scale//v.denominator) for v in row] for row in W]
    n = len(Z)
    previous = 1
    count = 0
    for k in range(n):
        pivot = Z[k][k]
        assert pivot
        count += (pivot*previous < 0)
        # Only the upper triangle is needed by symmetry.
        for i in range(k+1, n):
            for j in range(i, n):
                if not Z[i][j] and not (Z[k][i] and Z[k][j]):
                    continue
                t = pivot*Z[i][j] - Z[k][i]*Z[k][j]
                Z[i][j], rem = divmod(t, previous)
                assert rem == 0
        previous = pivot
    return count


def check(n):
    P = [{i: 1} for i in range(n+5)]
    U = list(map(J, P))
    V = list(map(J, U))
    a3P = [taper(taper(taper(p))) for p in P[:n]]
    A = [[inner(p, q) for q in P[:n]] for p in a3P]
    TU = list(map(tension, U[:n]))
    aV = list(map(taper, V[:n]))
    D = [[inner(u, w) - 4**2*inner(v, z)
          for w, z in zip(U, V)] for u, v in zip(TU, aV)]
    c, d = Q(2, 5)**3, Q(3, 50)
    assert c - Q((4*20)**2, ((2*n-1)*(2*n-3))**2) > d
    m = n-3
    B = [[A[i][j] - c*inner(P[i], P[j]) for j in range(n)] for i in range(m)]
    for numerator, wanted in [(1033632282409, 0), (1033632282410, 1),
                              (5680851854246, 1), (5680851854247, 2),
                              (20*10**12, 2)]:
        t = Q(numerator, 10**12)**2
        trial = [[A[i][j]+t*D[i][j] for j in range(n)] for i in range(n)]
        # Auxiliary low block, five tail modes and n trial coefficients.
        W = [[-b for b in row[:m]]+[0]*5+row for row in B]
        for k in range(n, n+5):
            row = [0]*(m+5)
            row[m+k-n] = d*inner(P[k], P[k])
            W.append(row+[t*D[j][k] for j in range(n)])
        for i in range(n):
            row = [B[j][i] for j in range(m)]+[t*v for v in D[i][n:]]
            row += [c*inner(P[i], P[j])+t*D[i][j] for j in range(n)]
            W.append(row)
        bounds = negatives(trial), negatives(W)-m
        print(n, numerator, *bounds)
        assert bounds == (wanted, wanted)


if __name__ == "__main__":
    print("n   10^12 times speed   lower and upper counts")
    check(20)
    check(24)
    print("Both cutoffs passed.")
