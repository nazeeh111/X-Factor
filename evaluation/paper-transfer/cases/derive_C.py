"""Private reference for C. Polynomial moments, then reciprocal spectra."""
from decimal import Decimal as D, localcontext
import math


def _moments(weight, start, length, max_power):
    # Integrals int_0^1 u^j w(start + length*u) du, evaluated analytically.
    poly = [D(0)] * len(weight)
    for j, c in enumerate(weight):
        for k in range(j+1):
            poly[k] += (c * math.comb(j, k) * (start**(j-k) if j != k else 1)
                        * length**k)
    return [sum(c/(k+j+1) for k, c in enumerate(poly))
            for j in range(max_power+1)]


def _matrices(t, h, degree=15, cells=1):
    """Return B, C, M, with C excluding the speed squared."""
    half = (1-h*t)/2
    weights = ([1, -3*t, 3*t*t, -t**3],
               [h+half-t/3, -h, -half, t/3],
               [1, -t])
    length = D(1) / cells
    if cells == 1:
        # x^2, ..., x^degree already impose the two essential conditions.
        shapes = [{k: D(1)} for k in range(2, degree+1)]
        size = degree-1
    else:
        # DOFs are value, derivative with respect to x at each vertex.
        assert degree == 3
        shapes = [{0: 1, 2: -3, 3: 2}, {1: length, 2: -2*length, 3: length},
                  {2: 3, 3: -2}, {2: -length, 3: length}]
        size = 2*cells

    def derivative(p):
        return {k-1: k*c for k, c in p.items() if k}

    result = []
    for order, weight in zip([2, 1, 0], weights):
        basis = shapes
        for _ in range(order):
            basis = [derivative(p) for p in basis]
        matrix = [[D(0)] * size for _ in range(size)]
        for cell in range(cells):
            moments = [x * length**(1-2*order) for x in
                       _moments(weight, cell*length, length, 2*(degree-order))]
            start = 2*cell-2 if cells > 1 else 0
            for a, pa in enumerate(basis):
                i = start+a
                if i < 0:
                    continue
                for b in range(a+1):
                    j = start+b
                    if j < 0:
                        continue
                    matrix[i][j] += sum(v*w*moments[k+l] for k,v in pa.items()
                                        for l,w in basis[b].items())
                    matrix[j][i] = matrix[i][j]
        result.append(matrix)
    return result


def _combine(A, b, B):
    return [[x + b*y for x, y in zip(r, s)] for r, s in zip(A, B)]


def _reduce(A, B):
    """Return symmetric L^-1 B L^-T, L L^T = A. Use extra precision first."""
    n = len(A)
    L = [[D(0)] * n for _ in range(n)]
    for i in range(n):
        for j in range(i+1):
            d = A[i][j] - sum(L[i][k]*L[j][k] for k in range(j))
            L[i][j] = d.sqrt() if i == j else d/L[j][j]

    def solve(R):
        # Forward substitution, returning the transpose.
        out = []
        for column in zip(*R):
            row = []
            for i, v in enumerate(column):
                row.append((v-sum(x*y for x,y in zip(L[i],row)))/L[i][i])
            out.append(row)
        return out

    Y = solve(solve(B))
    return [[float((x+y)/2) for x,y in zip(r,c)] for r,c in zip(Y,zip(*Y))]


def _roots(S):
    """Cyclic symmetric Jacobi on a small, already well-scaled matrix."""
    n = len(S)
    scale = max(abs(x) for row in S for x in row)
    for _ in range(80):
        changed = False
        for i in range(n):
            for j in range(i):
                a, b, d = S[i][i], S[i][j], S[j][j]
                if abs(b) <= scale * 1e-17:
                    continue
                changed = True
                z = (d-a)/(2*b)
                t = math.copysign(1, z)/(abs(z)+math.hypot(1,z))
                c = 1/math.sqrt(1+t*t)
                s = c*t
                S[i][i] = a-t*b
                S[j][j] = d+t*b
                S[j][i] = S[i][j] = 0
                for k in range(n):
                    if k == i or k == j:
                        continue
                    x, y = S[k][i], S[k][j]
                    S[i][k] = S[k][i] = c*x - s*y
                    S[j][k] = S[k][j] = s*x + c*y
        if not changed:
            return sorted((S[i][i] for i in range(n)), reverse=True)
    raise ArithmeticError("Jacobi failed to converge")


def _frequencies(operators, speed):
    B, C, M = operators
    spectrum = _roots(_reduce(_combine(B, speed*speed, C), M))
    return [1/math.sqrt(x) for x in spectrum[:3]]


def _crossings(operators, harmonic, cap):
    B, C, M = operators
    # B v = speed^2 (harmonic^2 M - C) v, which need not have a
    # positive definite matrix on the right. Count only positive roots in range.
    Dmat = [[harmonic**2 * m - c for m, c in zip(r, s)] for r, s in zip(M, C)]
    spectrum = _roots(_reduce(B, Dmat))
    return [1/math.sqrt(x) for x in spectrum if x > 0 and cap**2 * x >= 1]


def solve(data, precision=70):
    with localcontext() as ctx:
        ctx.prec = precision
        t, h = D(str(data['taper'])), D(str(data['hub']))
        speeds = data['speeds']
        low = _matrices(t,h,3,5)
        high = _matrices(t,h,15,1)
        middle = _matrices(t,h,9,1)
        refined = _matrices(t,h,21,1)
        return {'probe': [float(A[0][0]) for A in high],
                'cubic': [_frequencies(low,s) for s in speeds],
                'ritz': [_frequencies(high,s) for s in speeds],
                'orders': [_frequencies(op,max(speeds)) for op in (middle,refined)],
                'crossings': _crossings(high,data['harmonic'],max(speeds))}
