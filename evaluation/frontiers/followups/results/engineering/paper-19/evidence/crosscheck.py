"""Second replay: shifted Legendre coordinates, a bordered matrix and integer pivots."""
from collections import defaultdict
from fractions import Fraction as Q
from math import gcd

taper, hub = Q(3,5), Q(1,8)


def linear(*pairs):
    ans = defaultdict(Q)
    for scale, vec in pairs:
        for j, v in vec.items():
            ans[j] += scale*v
    return ans


def xmul(vec):
    r = defaultdict(Q)
    for j, v in vec.items():
        r[j] += v/2
        r[j+1] += v*(j+1)/(4*j+2)
        if j:
            r[j-1] += v*j/(4*j+2)
    return r


def primitive(vec):
    r = defaultdict(Q)
    for j, v in vec.items():
        r[j+1] += v/(4*j+2)
        if j:
            r[j-1] -= v/(4*j+2)
        else:
            r[0] += v/2
    return r


def area(v):
    return linear((1, v), (-taper, xmul(v)))


def tension(v):
    t1, t2, t3 = hub, (1-hub*taper)/2, -taper/3
    x1 = xmul(v)
    x2 = xmul(x1)
    return linear((t1+t2+t3, v), (-t1, x1), (-t2, x2), (-t3, xmul(x2)))


def dot(u, v):
    return sum((value*v.get(j, 0)/(2*j+1) for j, value in u.items()), Q(0))


def index(matrix):
    """Positive row scaling then fraction-free Schur steps, with sign and division checks."""
    table = []
    for i, row in enumerate(matrix):
        den = 1
        for j, x in enumerate(row):
            if x != matrix[j][i]:
                raise ArithmeticError('asymmetric matrix')
            den = den*x.denominator // gcd(den, x.denominator)
        table.append([x.numerator*(den//x.denominator) for x in row])
    old, negatives = 1, 0
    for k, line in enumerate(table):
        new = line[k]
        if not new:
            raise ArithmeticError('zero pivot')
        negatives += (new*old < 0)
        for row in table[k+1:]:
            for j in range(k+1, len(table)):
                row[j], rem = divmod(new*row[j] - row[k]*line[j], old)
                if rem:
                    raise ArithmeticError('inexact elimination')
        old = new
    return negatives


def replay(n):
    floor = (1-taper)**3
    d = floor - Q((4*20)**2, ((2*n-1)*(2*n-3))**2)
    if d <= 0:
        raise ArithmeticError('nonpositive tail reserve')
    allcols = range(n+5)
    p = [{i: Q(1)} for i in allcols]
    v = [primitive(u) for u in p]
    u = [primitive(y) for y in v]
    K = [[dot(area(area(area(p[i]))), p[j]) for j in range(n)] for i in range(n)]
    H = [[dot(tension(v[i]), v[j]) - 4**2 * dot(area(u[i]), u[j])
          for j in allcols] for i in allcols]
    m = n-3
    k = m+5
    W = [[K[i][j] - floor*dot(p[i], p[j]) for j in range(n)] for i in range(m)]

    def counts(speed):
        r = speed*speed
        F = [[K[i][j]+r*H[i][j] for j in range(n)] for i in range(n)]
        B = [[Q(0)]*(k+n) for _ in range(k+n)]
        for i in range(m):
            for j in range(m):
                B[i][j] = -W[i][j]
            for j in range(n):
                B[i][k+j] = B[k+j][i] = W[i][j]
        for i in range(5):
            B[m+i][m+i] = d/(2*(n+i)+1)
            for j in range(n):
                B[m+i][k+j] = B[k+j][m+i] = r*H[n+i][j]
        for i in range(n):
            for j in range(n):
                B[k+i][k+j] = floor*dot(p[i], p[j]) + r*H[i][j]
        return index(F), index(B)-m

    # Endpoints given as integers divided by 10^17.
    cases = (103363228240901830, 103363228240901831,
             568085185424694251, 568085185424694252, 20*10**17)
    return [counts(Q(t, 10**17)) for t in cases]


if __name__ == '__main__':
    for size in (16, 24):
        result = replay(size)
        print(size, result)
        if size == 24 and result != [(0,0), (1,1), (1,1), (2,2), (2,2)]:
            raise ArithmeticError('inertia mismatch')
        if size == 16 and result != [(0,1), (0,1), (1,2), (1,2), (2,2)]:
            raise ArithmeticError('expected coarser bounds at n=16')
