"""Optional independent assembly test via rational quadrature and bubbles."""
from fractions import Fraction as F
import check

def require(ok):
    if not ok:
        raise ArithmeticError("audit mismatch")

def product(a, b):
    p, v, w = a
    q, y, z = b
    return p*q, p*y + v*q, w*q + 2*v*y + p*z

def jets(t):
    # Value, first and second derivative from factored shape functions.
    u, v = (t, 1, 0), (1-t, -1, 0)
    a, b = product(u, u), product(v, v)
    p = [product(b, (1+2*t, 2, 0)), product(b, u),
         product(a, (3-2*t, -2, 0)), product(a, (t-1, 1, 0))]
    w = product(a, b)
    for _ in range(5):
        p.append(w)
        w = product(w, u)
    return p

def quadrature():
    # Solve the moment equations at 13 equally spaced points, exactly.
    ts = [F(i, 12) for i in range(13)]
    A = [[t**k for t in ts] + [F(1, k+1)] for k in range(13)]
    for k, row in enumerate(A):
        row[:] = [v/row[k] for v in row]
        for j, r in enumerate(A):
            if j != k:
                r[:] = [v-r[k]*x for v, x in zip(r, row)]
    weights = [row[-1] for row in A]
    for k in range(13):
        require(sum(w*t**k for w, t in zip(weights, ts)) == F(1, k+1))
    return [(t, w, jets(t)) for t, w in zip(ts, weights)]

RULE = quadrature()

def a(x):
    return 1 - F(3, 5)*x

def f(x):
    return (F(1, 8) + x)*a(x)

def tension(x):
    return (1-x)*(f(x) + 4*f((1+x)/2) + f(1))/6

def local(N, i, s):
    g = a(F(i+1, N))**3 - (4*s)**2*a(F(i, N))/(12*N**4)
    M = [[0]*9 for _ in range(9)]
    for t, weight, basis in RULE:
        x = (i+t)/N
        bend, spin, mass = a(x)**3*N**4, s*s*tension(x)*N*N, (4*s)**2*a(x)
        for j, (p, v, w) in enumerate(basis):
            for k in range(j, 9):
                r, u, z = basis[k]
                if j < 4:
                    value = (bend*w*z + spin*v*u - mass*p*r)/N**4
                else:
                    value = g*w*z
                M[j][k] += weight*value
    H = [row[:4] for row in M[:4]]
    for k in range(8, 3, -1):
        require(M[k][k] > 0)
        for j in range(k):
            for r in range(j, k):
                M[j][r] -= M[j][k]*M[r][k]/M[k][k]
    return H, [row[:4] for row in M[:4]]

def reverse_inertia(M):
    # Use a full matrix, eliminating the last coordinate first.
    n = len(M)
    A = [[M[min(i,j)][max(i,j)] for j in range(n)] for i in range(n)]
    count = 0
    while A:
        bottom = A.pop()
        d = bottom.pop()
        require(d != 0)
        count += (d < 0)
        for row in A:
            c = row.pop()
            if c:
                row[:] = [x - c*y/d for x, y in zip(row, bottom)]
    return count

def compare(N, speed, expected):
    s = F(speed)
    H, L = ([[0]*(2*N) for _ in range(2*N)] for _ in range(2))
    for i in range(N):
        h, l = local(N, i, s)
        indices = (2*i-2, 2*i-1, 2*i, 2*i+1)
        for j, row in enumerate(indices):
            if row >= 0:
                for k in range(j, 4):
                    col = indices[k]
                    H[row][col] += h[j][k]
                    L[row][col] += l[j][k]
    require(reverse_inertia(H) == reverse_inertia(L) == expected)
    require((H, L) == check.matrices(N, s))

if __name__ == "__main__":
    for N, speed, hpiv, lpiv in check.cases:
        compare(N, speed, len(hpiv))
        print(N, speed, "both matrices and reverse counts agree", flush=True)
