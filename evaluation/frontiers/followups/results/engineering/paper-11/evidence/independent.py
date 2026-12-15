"""Separate Gram construction and determinant-sign check for the two bounds."""
from fractions import Fraction as Q
from math import lcm


def combine(*terms):
    out = {}
    for factor, vector in terms:
        for i, x in vector.items():
            out[i] = out.get(i, 0) + factor*x
    return out


def op(v, integrate=False):
    """Apply J, or multiplication by x, to Legendre coefficients."""
    terms = []
    for i, a in v.items():
        d = Q(a, 2*(2*i+1))
        if integrate:
            terms += [(d, {i+1: 1}), (-d, {i-1: 1}) if i else (d, {0: 1})]
        else:
            terms += [(Q(a, 2), {i: 1}), ((i+1)*d, {i+1: 1})]
            if i:
                terms.append((i*d, {i-1: 1}))
    return combine(*terms)


def taper(v):
    return combine((1, v), (-Q(3, 5), op(v)))


def tension(v):
    # (1-x)(31+21x-16x²)/80
    p = combine((Q(31, 80), v), (Q(21, 80), op(v)), (-Q(1, 5), op(op(v))))
    return combine((1, p), (-1, op(p)))


def inner(left, right):
    return sum(Q(a * right.get(i, 0), 2*i+1) for i, a in left.items())


def operators(n):
    v = [{i: 1} for i in range(n)]
    j = [op(x, True) for x in v]
    jj = [op(x, True) for x in j]

    def matrix(vectors, weight):
        right = [weight(x) for x in vectors]
        return [[inner(x, y) for y in right] for x in vectors]

    return (matrix(v, lambda x: x), matrix(v, lambda x: taper(taper(taper(x)))),
            matrix(j, tension), matrix(jj, taper))


def signs(matrix):
    """Inertia via leading principal minor sign changes and integer Bareiss."""
    n = len(matrix)
    a = []
    for i, row in enumerate(matrix):
        if any(row[j] != matrix[j][i] for j in range(n)):
            raise ValueError("asymmetry")
        # Positive row scalings preserve signs of all leading minors.
        scale = lcm(*(x.denominator for x in row))
        a.append([x.numerator * (scale // x.denominator) for x in row])
    prev = 1
    out = ''
    for i in range(n):
        d = a[i][i]
        if d == 0:
            raise ArithmeticError("zero leading minor")
        out += '+' if (d > 0) == (prev > 0) else '-'
        for j in range(i+1, n):
            for k in range(i+1, n):
                v = d*a[j][k] - a[j][i]*a[i][k]
                a[j][k], rem = divmod(v, prev)
                if rem:
                    raise ArithmeticError("nonintegral Bareiss division")
        prev = d
    return out


def bounds(matrices, s):
    g,k,t,m = matrices
    n = len(g)
    r = n-5
    c = Q(1, 16)
    z = 16*s*s
    if not c*((2*n-1)*(2*n-3))**2 > 2*z:
        raise ValueError("tail coefficient")
    a, h, b = [], [], []
    for i in range(n):
        w = [x+s*s*y for x, y in zip(k[i], t[i])]
        h.append([x-c*y for x, y in zip(w, g[i])])
        a.append([x-z*y for x, y in zip(w, m[i])])
        b.append([c*g[i][j]-z*m[i][j]*(1+(min(i,j) >= r)) for j in range(n)])
    augmented = [[-x for x in row[:r]] + row for row in h[:r]]
    augmented += [row[:r]+other for row, other in zip(h,b)]
    full = signs(augmented)
    if full[:r] != '-'*r:
        raise ValueError("negative definite leading block")
    return signs(a), full[r:]


if __name__ == '__main__':
    import solve
    for n, cases in [(22, solve.TESTS), (16, [('5.680851854247', None)])]:
        matrices = operators(n)
        if matrices != solve.forms(n):
            raise ValueError("Gram matrices differ")
        for value, count in cases:
            pair = bounds(matrices, Q(value))
            if pair != solve.certify(matrices, Q(value)):
                raise ValueError("signs differ")
            indices = tuple(w.count('-') for w in pair)
            expected = (count, count) if count is not None else (1, 2)
            if indices != expected:
                raise ValueError("unexpected inertia")
            print(n, value, *indices)
