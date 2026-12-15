"""Alternative exact replay in shifted Legendre coordinates with integer minors."""
from fractions import Fraction as F
from math import gcd

N = 20


# Sparse shifted-Legendre coefficients indexed from 0.
def unit(i):
    return {i: F(1)}


def combine(*terms):
    out = {}
    for c, p in terms:
        for i, v in p.items():
            out[i] = out.get(i, 0) + c * v
    return {i: a for i, a in out.items() if a}


def X(p):
    terms = []
    for i, a in p.items():
        terms.extend([(a / 2, unit(i)), ((i+1) * a / (4*i+2), unit(i+1))])
        if i:
            terms.append((i * a / (4*i+2), unit(i-1)))
    return combine(*terms)


def J(p):
    terms = []
    for i, a in p.items():
        t = a / (4*i+2)
        terms.append((t, unit(i+1)))
        terms.append((-t, unit(i-1)) if i else (t, unit(0)))
    return combine(*terms)


def area(p):
    return combine((1, p), (F(-3, 5), X(p)))


def inner(p, q):
    return sum((v * q.get(i, 0) / (2*i+1) for i, v in p.items()), F(0))


def load_coefficients():
    # Differentiate the load integral to recover -(1/8+x)(1-3x/5).
    slope = [-F(1, 8), F(3, 40)-1, F(3, 5)]
    high = [c/(i+1) for i, c in enumerate(slope)]
    return [-sum(high)] + high


def load(p):
    terms = []
    for c in load_coefficients():
        terms.append((c, p))
        p = X(p)
    return combine(*terms)


def blocks():
    L = [unit(i) for i in range(N+5)]
    v = [J(p) for p in L]
    u = [J(p) for p in v]
    K, H = [], []
    for i in range(N):
        d = area(area(area(L[i])))
        t = load(v[i])
        m = area(u[i])
        K.append([inner(d, p) for p in L])
        H.append([inner(t, w) - 16*inner(m, z) for w, z in zip(v, u)])
    return K, H


def correction_weight(coarse=False):
    W = []
    for i in range(N, N+5):
        p = unit(i)
        if coarse:
            q = combine((F(125, 8), p))
        else:
            q = combine((1, p), (2, X(p)), (13, X(X(p))))
        W.append([F(10, 9)*(2*i+1)*(2*j+1)*inner(q, unit(j))
                  for j in range(N, N+5)])
    return W


def correction(rows, W):
    # C holds couplings to unnormalized L_N,...,L_(N+4).
    C = [row[N:] for row in rows]
    CW = [[sum(x*y for x, y in zip(c, w)) for w in zip(*W)] for c in C]
    return [[rows[i][j] - sum(x*y for x, y in zip(cw, c))
             for j, c in enumerate(C)] for i, cw in enumerate(CW)]


def sign_changes(matrix):
    # Scale by a common positive integer, then use Bareiss elimination.
    D = 1
    for row in matrix:
        for x in row:
            if not isinstance(x, F):
                raise TypeError("Expected rational entries")
            D = D // gcd(D, x.denominator) * x.denominator
    M = [[x.numerator * (D // x.denominator) for x in row] for row in matrix]
    if M != [list(col) for col in zip(*M)]:
        raise ArithmeticError("Asymmetric form")
    prev = 1
    changes = []
    for i in range(N):
        pivot = M[i][i]  # determinant of the leading block of size i+1
        if not pivot:
            raise ArithmeticError("Singular leading block")
        if pivot * prev < 0:
            changes.append(i)
        for j in range(i+1, N):
            for k in range(i+1, N):
                val = M[j][k]*pivot - M[j][i]*M[i][k]
                M[j][k], remain = divmod(val, prev)
                if remain:
                    raise ArithmeticError("Inexact division")
        prev = pivot
    return changes


def main():
    K, H = blocks()
    W = correction_weight()
    for numerator, expected in [
        (1033632282409, []),
        (1033632282410, [12]),
        (5680851854246, [0]),
        (5680851854247, [0, 17]),
        (20 * 10**12, [0, 1]),
    ]:
        s = F(numerator, 10**12)
        rows = [[a + s*s*b for a, b in zip(k, h)] for k, h in zip(K, H)]
        g = sign_changes([r[:N] for r in rows])
        b = sign_changes(correction(rows, W))
        print(s, "| G", g, "| B", b)
        if g != expected or b != expected:
            raise ArithmeticError("Leading minor check failed")
        if s == 20:
            coarse = sign_changes(correction(rows, correction_weight(coarse=True)))
            print("Coarse constant bound at 20 | B", coarse)
            if coarse != [0, 1, 19]:
                raise ArithmeticError("Unexpected coarse bound control")


if __name__ == "__main__":
    main()
