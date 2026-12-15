"""Second calculation: polynomial arithmetic and bordered integer determinants."""
from fractions import Fraction as Q
from itertools import zip_longest
from math import lcm


def add(f, g):
    return [x+y for x, y in zip_longest(f, g, fillvalue=0)]


def scale(c, f):
    return [c*x for x in f]


def product(f, g):
    h = [0] * (len(f)+len(g)-1)
    for i, x in enumerate(f):
        for j, y in enumerate(g):
            h[i+j] += x*y
    return h


def primitive(f):
    return [0]+[Q(c, j+1) for j, c in enumerate(f)]


def gram(weight, basis):
    left = [product(weight, f) for f in basis]
    return [[sum(primitive(product(f, g))) for g in basis] for f in left]


def legendre(count):
    L = [[1], [-1, 2]]
    for k in range(1, count-1):
        q = add(scale(2*k+1, product([-1, 2], L[k])), scale(-k, L[k-1]))
        assert all(t % (k+1) == 0 for t in q)
        L.append([t//(k+1) for t in q])
    return L


def pivots(B):
    """Signs via consecutive leading minors of a positive integer scaling."""
    size = len(B)
    assert all(len(row) == size for row in B)
    assert all(B[i][j] == B[j][i] for i in range(size) for j in range(i))
    d = lcm(*(v.denominator for row in B for v in row))
    M = [[v.numerator*(d//v.denominator) for v in row] for row in B]
    prev = 1
    neg = []
    for k in range(size):
        det = M[k][k]
        if det == 0:
            raise ArithmeticError("singular leading minor")
        if det*prev < 0:
            neg.append(k+1)
        for i in range(k+1, size):
            for j in range(k+1, size):
                t = det*M[i][j] - M[i][k]*M[k][j]
                M[i][j], rem = divmod(t, prev)
                if rem:
                    raise ArithmeticError("non-exact Bareiss division")
        prev = det
    return neg


n = 20
b = n-3
tail = range(n, n+5)
low = range(n)
small = range(b)
a = [1, -Q(3, 5)]
m = sum(a)**3
delta = Q(1, 20)
cube = product(product(a, a), a)
load = primitive(product([Q(1, 8), 1], a))
T = add([sum(load)], scale(-1, load))
L = legendre(n+5)
D = gram([1], L)
assert all(D[i][j] == Q(i == j, 2*i+1) for i in range(n+5) for j in range(n+5))
R = gram(add(cube, [-m]), L[:n])
V = [primitive(f) for f in L]
G = gram(T, V)
M = gram(a, [primitive(f) for f in V])
H = [[g-4**2*w for g, w in zip(grow, mrow)] for grow, mrow in zip(G, M)]

for numerator in (1033632282409, 1033632282410, 5680851854246, 5680851854247, 20*10**12):
    s = Q(numerator, 10**12)
    z = s**2
    B = [[m*D[i][j] + z*H[i][j] for j in low] for i in low]
    U = [add(B[i], R[i]) for i in low]

    # Eliminate the first two diagonal blocks to recover the lower form.
    W = [[-R[i][j] for j in small] + [0]*5 + R[i] for i in small]
    W += [[0]*b + [delta*D[k][l] for l in tail] + [z*H[k][j] for j in low]
          for k in tail]
    W += [R[i][:b] + [z*H[i][k] for k in tail] + B[i] for i in low]

    neg = pivots(W)
    assert neg[:b] == list(range(1, b+1))
    assert all(i > b+5 for i in neg[b:])
    lower = [i-(b+5) for i in neg[b:]]
    upper = pivots(U)
    print(s, lower, upper)
    assert lower == upper
