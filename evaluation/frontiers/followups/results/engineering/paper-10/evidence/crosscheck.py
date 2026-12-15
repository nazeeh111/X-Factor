"""A second, independent construction and integer sign calculation."""
from fractions import Fraction as F
from math import factorial as fac, lcm

N = 26
m = N - 3
delta = F(1, 32)
eps = F(6400, 51**2 * 49**2)


def product(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return out


a = [1, F(-3, 5)]
a3 = product(product(a, a), a)
q = product([F(1, 8), 1], a)
integ = [F(c, j+1) for j, c in enumerate(q)]
T = [sum(integ)] + [-c for c in integ]


def moment(weight, p, k=0, h=0):
    """Integral of weight times x^p times J^h L_k, with k >= h."""
    if k < h:
        raise ValueError()
    return sum(c*F((-1)**h * fac(i) * fac(i+h),
                   fac(i+h-k) * fac(i+h+k+1))
               for i, c in enumerate(weight, p) if i+h >= k)


def compact(i, j):
    """Entry of E_1, monomial row and monomial or shifted Legendre column."""
    if j < N:
        b = moment(T, i+j+2)
        c = moment(a, i+j+4)
        return (b - F(16, (i+2)*(j+2))*c) / ((i+1)*(j+1))
    b = moment(T, i+1, j, 1)
    c = moment(a, i+2, j, 2)
    return (b - F(16, i+2)*c) / (i+1)


def signs(Q):
    """Integer elimination after clearing denominators by a positive scalar."""
    n = len(Q)
    scale = lcm(*(x.denominator for row in Q for x in row))
    Y = [[x.numerator*(scale//x.denominator) for x in row] for row in Q]
    previous, negative = 1, []
    for k in range(n):
        pivot = Y[k][k]
        if not pivot:
            raise ArithmeticError("zero pivot")
        if pivot*previous < 0:
            negative.append(k+1)
        for i in range(k+1, n):
            for j in range(i, n):
                quotient, rem = divmod(pivot*Y[i][j]-Y[k][i]*Y[k][j], previous)
                if rem:
                    raise ArithmeticError("inexact division")
                Y[i][j] = quotient
        previous = pivot
    return negative


def main():
    stiffness = [moment(a3, p) for p in range(2*N)]
    surplus = [stiffness[p] - delta/(p+1) for p in range(2*N)]
    e = [[compact(i, j) for j in range(N+5)] for i in range(N)]
    for numerator, expected in [(1033632282409018, []),
                                (1033632282409019, [15]),
                                (5680851854246942, [1]),
                                (5680851854246943, [1, 19]),
                                (20*10**15, [1, 2])]:
        t = F(numerator, 10**15)**2
        R = [[stiffness[i+j]+t*e[i][j] for j in range(N)] for i in range(N)]
        M = [[-surplus[i+j] for j in range(m)] +
             [surplus[i+j] for j in range(N)] + [0]*5 for i in range(m)]
        for i in range(N):
            M.append([surplus[i+j] for j in range(m)] +
                     [delta/(i+j+1)+t*e[i][j] for j in range(N)] +
                     [t*e[i][j] for j in range(N, N+5)])
        for i in range(N, N+5):
            M.append([0]*m + [t*e[j][i] for j in range(N)] +
                     [((delta-eps)/(2*i+1) if j == i else 0)
                      for j in range(N, N+5)])
        a_R, a_M = signs(R), signs(M)
        if a_R != expected or a_M != list(range(1, m+1)) + [m+j for j in expected]:
            raise ArithmeticError("unexpected signs")
        print(numerator, "/ 10^15 verified")


if __name__ == "__main__":
    main()
