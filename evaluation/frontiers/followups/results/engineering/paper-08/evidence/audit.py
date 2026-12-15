"""Independent endpoint audit via polynomial quadrature and integer elimination."""
from fractions import Fraction as F
from math import lcm

K = 21
N = K + 5
alpha = F(1, 40)
den = 10**12
numerators = (1033632282409, 1033632282410, 5680851854246, 5680851854247,
              20 * den)


def quadrature(d):
    # Integrate Lagrange cardinal polynomials at x=j/d.
    nodes = [F(j, d) for j in range(d+1)]
    weights = []
    for j in range(d+1):
        p, scale = [1], 1
        for i in range(d+1):
            if i != j:
                # p <- (d*x-i) * p
                p = [d*a - i*b for a, b in zip([0]+p, p+[0])]
                scale *= j-i
        weights.append(sum(F(c, scale*(r+1)) for r, c in enumerate(p)))
    for r in range(d+1):
        if sum(w*x**r for x, w in zip(nodes, weights)) != F(1, r+1):
            raise ArithmeticError("quadrature mismatch")
    return list(zip(nodes, weights))


def data():
    def a(x):
        return 1 - F(3, 5)*x

    def integrand(x):
        return (F(1, 8) + x)*a(x)

    # The integrand defining tension is quadratic. Simpson's rule is exact.
    def tension(x):
        return (1-x)*(integrand(x) + 4*integrand((x+1)/2) + integrand(1))/6

    matrices = [[[0]*N for _ in range(N)] for _ in range(4)]
    for x, w in quadrature(2*N + 3):
        t = 1-x
        f = [(i+1)*(i+2)*t**i for i in range(N)]
        v = [(i+2)*(1-t**(i+1)) for i in range(N)]
        u = [(i+2)*x - 1 + t**(i+2) for i in range(N)]
        for A, vec, c in zip(matrices, (f, f, v, u),
                             (alpha, a(x)**3, tension(x), a(x))):
            for i in range(N):
                coeff = w*c*vec[i]
                for j in range(i+1):
                    A[i][j] += coeff*vec[j]
    common = lcm(*(x.denominator for A in matrices for row in A for x in row))
    for A in matrices:
        for i in range(N):
            for j in range(i+1):
                x = A[i][j]
                A[i][j] = A[j][i] = x.numerator*(common//x.denominator)
    return matrices


def negatives(A):
    # The current trailing block equals the true Schur complement times prev.
    prev, count = 1, 0
    for i in range(len(A)):
        pivot = A[i][i]
        if not pivot:
            raise ArithmeticError("zero pivot")
        count += (pivot < 0) != (prev < 0)
        for j in range(i+1, len(A)):
            for k in range(i+1, len(A)):
                value = pivot*A[j][k] - A[j][i]*A[i][k]
                A[j][k], rem = divmod(value, prev)
                if rem:
                    raise ArithmeticError("inexact division")
        prev = pivot
    return count


def main():
    if not F(16*400, ((2*K-1)*(2*K-3))**2) < alpha <= F(4, 125):
        raise ArithmeticError("tail estimate failed")
    A, B, R, M = data()  # A is alpha*D. All forms share one positive scaling.
    indices = range(N)
    bounds = []
    for num in numerators:
        G = [[den**2*(B[i][j]-A[i][j]) + num**2*R[i][j]
              for j in indices] for i in indices]
        H = [[den**2*A[i][j] - 16*num**2*M[i][j]
              for j in indices] for i in indices]
        Q = [[G[i][j]+H[i][j] for j in indices] for i in indices]
        # Reverse the two blocks relative to the report, also testing a
        # different elimination order.
        W = [H[i] + G[i][:K] for i in indices]
        W += [G[i] + [-x for x in G[i][:K]] for i in range(K)]
        lo, hi = negatives(Q), negatives(W)-K
        bounds.append((lo, hi))
        print(num, "/", den, "lower", lo, "upper", hi)
    if bounds != [(j, j) for j in (0, 1, 1, 2, 2)]:
        raise ArithmeticError("endpoint count mismatch")


if __name__ == "__main__":
    main()
