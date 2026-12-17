"""Exact arithmetic certificate for the continuum speed enclosures. Python 3.8+."""
from fractions import Fraction as F
from math import comb

N = 16                          # degrees below N in the trial space for u''
M = N + 5                       # also keep the next five coordinates in the lower bound
D = F(1, 50)                    # coefficient of the tail norm
cases = [
    # Decimal strings are rational speeds. Pivot positions start at 1.
    ("1.033632282409", ()),
    ("1.033632282410", (13,)),
    ("5.680851854246", (1,)),
    ("5.680851854248", (1, 16)),
    ("20",             (1, 2)),
]


def poly(n):                    # coefficients of shifted Legendre P_n, low to high
    return [(-1)**(n-k) * comb(n, k) * comb(n+k, k) for k in range(n+1)]


def moment(coeffs, n):          # integral x^n times polynomial with these coefficients
    return sum((F(c, n+i+1) for i, c in enumerate(coeffs)), F(0))


a = [1, -F(3, 5)]
a3 = [1, -F(9, 5), F(27, 25), -F(27, 125)]
T = [F(31, 80), -F(1, 8), -F(37, 80), F(1, 5)]
b = [F(3, 4), -F(3, 5)]        # a - 1/4
P = [poly(i) for i in range(M)]


def project(matrix, i, j):      # bilinear form on P_i, P_j from monomial table
    return sum(c*d*matrix[k][l] for k, c in enumerate(P[i])
               for l, d in enumerate(P[j]))


def gram(f):
    return [[f(i, j) for j in range(M)] for i in range(M)]


def rotational(i, j):
    return (moment(T, i+j+2) - 16*moment(a, i+j+4)/((i+2)*(j+2))) / ((i+1)*(j+1))


def form_parts():
    # On all but the high-high block, use exactly the original form.
    bend = gram(lambda i, j: moment(a3, i+j))
    rot = gram(rotational)
    mul = gram(lambda i, j: moment(b, i+j))
    # H[k,j] = integral P_k (a - 1/4) P_j
    H = {(k,j): project(mul,k,j) for k in range(M-1) for j in range(N,M)}
    A = gram(lambda i, j: F(0))
    B = gram(lambda i, j: F(0))
    for j in range(M):
        for i in range(j+1):
            if i < N:
                A[i][j] = A[j][i] = project(bend, i, j)
                B[i][j] = B[j][i] = project(rot, i, j)
            else:
                product = sum((2*k+1)*H[k,i]*H[k,j] for k in range(M-1))
                norm = D/(2*j+1) if i == j else 0
                A[i][j] = A[j][i] = F(3,2)*product + norm
    return A, B


def negatives(A, B, speed):
    # Congruence diagonalization in increasing degree. The first N pivots
    # also diagonalize the trial block, which is the leading principal block.
    C = gram(lambda i, j: A[i][j] + speed**2*B[i][j])
    rows = []
    for k in range(M):
        pivot = C[k][k]
        if pivot == 0:
            raise ArithmeticError("zero pivot")
        if pivot < 0:
            rows.append(k+1)
        for i in range(k+1, M):
            factor = C[i][k] / pivot
            for j in range(k+1, M):
                C[i][j] -= factor*C[k][j]
    return tuple(rows)


def main():
    loss = F(16*20**2, (4*N*N-1)*(4*(N-1)**2-1))
    if F(1,32) - F(1,1000) - loss < D:
        raise ValueError("tail constant too large")
    A, B = form_parts()
    print("speed            trial negatives   lower-form negatives (1-based)")
    for label, expected in cases:
        slots = negatives(A, B, F(label))
        trial = tuple(i for i in slots if i <= N)
        print(f"{label:16} {str(trial):17} {slots}")
        if trial != expected or slots != expected:
            raise ValueError(f"failed at {label}")
    print("All pivots nonzero. Exact sign checks passed.")


if __name__ == "__main__":
    main()
