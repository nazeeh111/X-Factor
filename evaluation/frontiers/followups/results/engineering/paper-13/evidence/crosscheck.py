"""Independent integer check using augmented forms and leading minors."""
from math import gcd

N = 20
den = 10**12
tests = [
    (1033632282409, [], []),
    (1033632282410, [13], [13]),
    (5680851854246, [1], [1]),
    (5680851854247, [1, 18], [1, 17]),
    (20*den, [1, 2], [1, 2]),
]


def exact(x, y):
    z, r = divmod(x, y)
    if r:
        raise ArithmeticError("nonintegral quotient")
    return z


# Scale all integrals by D. Every division below is checked.
L = 1
for k in range(1, 2*N+6):
    L = L*k//gcd(L, k)
D = 6000*L


def one(k):
    return exact(D, k+1)


def mass(k):
    return one(k)-exact(3*one(k+1), 5)


def tension(k):
    # Swap the order in the integral of x^k T(x).
    return exact(mass(k+1)+8*mass(k+2), 8*(k+1))


def stiff(k):
    return mass(k)+exact(9*mass(k+2)-30*mass(k+1), 25)


def floor(k):
    return exact(8*one(k), 125)


def excess(k):
    return stiff(k)-floor(k)


def assemble(num):
    # u_i = x^(i+2), z_i = C_i x^i, u'_i = B_i x^(i+1).
    q, t = den**2, num**2
    C = [(i+1)*(i+2) for i in range(N)]
    B = [i+2 for i in range(N)]
    pieces = [
        (N-3, den, excess, C, 0),
        (N-4, num, tension, B, 1),
        (N-3, 4*num, mass, [1]*N, 2),
    ]
    size = sum(b[0] for b in pieces)
    H = [[0]*(size+N) for _ in range(size+N)]
    U = [[0]*N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            k = i+j
            a = q*C[i]*C[j]
            b = t*mass(k+4)
            U[i][j] = a*stiff(k) + t*B[i]*B[j]*tension(k+2) - 16*b
            H[size+i][size+j] = a*floor(k) - 32*b
    row = 0
    for dim, scale, moment, mult, shift in pieces:
        for i in range(dim):
            for j in range(dim):
                H[row+i][row+j] = -moment(i+j)
            for j in range(N):
                v = scale*mult[j]*moment(i+j+shift)
                H[row+i][size+j] = H[size+j][row+i] = v
        row += dim
    return U, H, size


def negatives(A):
    # Bareiss elimination. The diagonal values encountered are consecutive
    # leading principal determinants. A sign change gives a negative pivot.
    prev = 1
    result = []
    n = len(A)
    for i in range(n):
        det = A[i][i]
        if not det:
            raise ArithmeticError("zero leading determinant")
        if (det < 0) != (prev < 0):
            result.append(i+1)
        for j in range(i+1, n):
            for k in range(j, n):
                A[j][k] = exact(det*A[j][k]-A[i][j]*A[i][k], prev)
        prev = det
    return result


if __name__ == "__main__":
    for num, upper, lower in tests:
        U, H, h = assemble(num)
        neg_u = negatives(U)
        neg_h = negatives(H)
        if neg_u != upper or neg_h != list(range(1,h+1))+[h+i for i in lower]:
            raise ArithmeticError("negative pivots differ")
        print(num, "/", den, "trial", neg_u, "lower", [j-h for j in neg_h if j > h])
