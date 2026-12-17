"""Rational continuum bounds for the clamped/free beam with mu = 4s."""
from fractions import Fraction as Q
from math import comb, lcm

WIDTH = 5
C = Q(1, 16)
N = 22
TESTS = (
    ("1.033632282409", 0),
    ("1.033632282410", 1),
    ("5.680851854246", 1),
    ("5.680851854247", 2),
    ("20", 2),
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def gram(n, d, weight):
    """Gram matrix in J^d P_i(2x-1), with weight in ascending powers."""
    # Integrate the monomial basis first. J^d x^i = x^(i+d)/den[i].
    require(d in (0, 1, 2), "integration order")
    den = [1 if d == 0 else i+1 if d == 1 else (i+1)*(i+2) for i in range(n)]
    moment = [sum(Q(w)/(k+2*d+r+1) for r, w in enumerate(weight))
              for k in range(2*n-1)]
    g = [[moment[i+j]/(den[i]*den[j]) for j in range(n)] for i in range(n)]
    # Clear denominators once so the two-sided basis change uses integers.
    scale = lcm(*(v.denominator for row in g for v in row))
    g = [[v.numerator*(scale // v.denominator) for v in row] for row in g]
    b = [[(-1)**(i-j)*comb(i,j)*comb(i+j,j) for j in range(i+1)] for i in range(n)]

    def product(rows, cols):
        # Missing trailing entries of a row/column are zero.
        return [[sum(x*y for x, y in zip(row, col)) for col in cols] for row in rows]

    result = product(product(b, g), b)  # b*g^T*b^T, using symmetry of g
    return [[Q(z, scale) for z in row] for row in result]


def forms(n):
    g = gram(n, 0, [1])
    k = gram(n, 0, [1, -Q(9,5), Q(27,25), -Q(27,125)])
    t = gram(n, 1, [Q(31,80), -Q(1,8), -Q(37,80), Q(1,5)])
    m = gram(n, 2, [1, -Q(3,5)])
    for i in range(n):
        for j in range(n):
            require(g[i][j] == (Q(1,2*i+1) if i == j else 0), "normalization")
            for matrix, width in ((k,3), (t,5), (m,5)):
                require(matrix[i][j] == matrix[j][i], "symmetry")
                require(abs(i-j) <= width or matrix[i][j] == 0, "bandwidth")
    return g, k, t, m


def eliminate(a, count):
    """In-place symmetric Schur updates, using only the upper triangle."""
    n = len(a)
    signs = ''
    for i in range(count):
        p = a[i][i]
        require(p != 0, "zero pivot")
        signs += '-' if p < 0 else '+'
        end = min(i+1+WIDTH, n)
        for j in range(i+1, end):
            alpha = a[i][j]/p
            for k in range(j, end):
                a[j][k] -= alpha*a[i][k]
    return signs


def certify(data, s):
    g, k, t, m = data
    n = len(g)
    r = n-WIDTH
    require(n >= 7 and isinstance(s, Q) and 0 <= s <= 20, "range")
    w, z = s*s, 16*s*s
    tail = C - 2*z / ((2*n-1)*(2*n-3))**2
    require(tail > 0, "tail coefficient")
    q = [[k[i][j] + w*t[i][j] - z*m[i][j] for j in range(n)] for i in range(n)]
    h = [[k[i][j] + w*t[i][j] - C*g[i][j] for j in range(n)] for i in range(n)]
    require(eliminate(h, r) == '+'*r, "positive block")
    lower = [row[:] for row in q]
    for i in range(r, n):
        for j in range(i, n):
            lower[i][j] -= h[i][j] + z*m[i][j]
    return eliminate(q, n), eliminate(lower, n)


def check():
    data = forms(N)
    print("Speed, restriction pivots, lower-bound pivots, count")
    for value, count in TESTS:
        restriction, lower = certify(data, Q(value))
        require(restriction.count('-') == lower.count('-') == count, "crossing count")
        print(value, restriction, lower, count)


if __name__ == '__main__':
    check()
