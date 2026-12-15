"""Rational inertia certificates for the continuum beam, using only the standard library."""
from fractions import Fraction as Q
from math import factorial


a = (Q(1), Q(-3, 5))
a3 = (Q(1), Q(-9, 5), Q(27, 25), Q(-27, 125))
T = (Q(31, 80), Q(-1, 8), Q(-37, 80), Q(1, 5))
c = Q(8, 125)


def moment(poly, power):
    """Integral from 0 to 1 of x**power times poly, coefficients low to high."""
    return sum(v / (power + k + 1) for k, v in enumerate(poly))


def leg(power, j):
    """Integral of x**power times shifted Legendre polynomial L_j."""
    if power < j:
        return Q(0)
    return Q(factorial(power)**2, factorial(power-j)*factorial(power+j+1))


def cross(i, j):
    """(G-16M)(x**i,L_j), for j >= 2."""
    g = -sum(v * leg(i+2+k, j) / ((i+1)*(i+2+k))
             for k, v in enumerate(T))
    m = sum(v * leg(i+4+k, j) / ((i+1)*(i+2)*(i+3+k)*(i+4+k))
            for k, v in enumerate(a))
    return g - 16*m


def eliminate(matrix, count):
    """Symmetric Schur elimination. Return pivot signs and remaining matrix."""
    x = [row[:] for row in matrix]
    signs = ''
    for t in range(count):
        pivot = x[t][t]
        if not pivot:
            raise ArithmeticError("zero pivot")
        signs += '+' if pivot > 0 else '-'
        for i in range(t+1, len(x)):
            r = x[i][t] / pivot
            for j in range(t+1, i+1):
                x[i][j] -= r * x[j][t]
    # Only the lower triangle was updated. Return the full symmetric remainder.
    return signs, [[x[max(i, j)][min(i, j)] for j in range(count, len(x))]
                   for i in range(count, len(x))]


class Bounds:
    def __init__(self, n):
        self.n = n
        self.d = c - Q(6400, ((2*n-1)*(2*n-3))**2)
        if n < 5 or self.d <= 0:
            raise ValueError("tail bound requires larger n")

        def matrix(entry):
            return [[entry(i, j) for j in range(n)] for i in range(n)]

        self.K = matrix(lambda i, j: moment(a3, i+j))
        self.H = matrix(lambda i, j: (moment(T, i+j+2)
                              - 16*moment(a, i+j+4)/((i+2)*(j+2)))/((i+1)*(j+1)))
        weight = matrix(lambda i, j: self.K[i][j] - c/(i+j+1))
        signs, loss = eliminate(weight, n-3)
        if '-' in signs:
            raise ArithmeticError("weight not positive")
        self.R = matrix(lambda i, j: loss[i-n+3][j-n+3]
                         if min(i,j) >= n-3 else Q(0))

        cols = range(n, n+5)
        z = [[cross(i, j) for j in cols] for i in range(n)]
        self.S = matrix(lambda i, k: sum((2*j+1)*z[i][j-n]*z[k][j-n] for j in cols))

    def signs(self, speed, lower):
        """Pivot signs of trial matrix or continuum lower comparison."""
        r = Q(speed)**2
        if r > 400:
            raise ValueError("speed out of range")
        t = r*r/self.d
        matrix = [[self.K[i][j] + r*self.H[i][j]
                   - (self.R[i][j] + t*self.S[i][j] if lower else 0)
                   for j in range(self.n)] for i in range(self.n)]
        return eliminate(matrix, self.n)[0]


points = [('1.03363228240901830', 0), ('1.03363228240901831', 1),
          ('5.68085185424694251', 1), ('5.68085185424694252', 2),
          ('20', 2)]


def certify():
    bounds = Bounds(24)
    print('n =', bounds.n, 'd =', bounds.d)
    print('speed                F pivots                  B pivots                  count')
    for speed, expected in points:
        fs = bounds.signs(speed, lower=False)
        bs = bounds.signs(speed, lower=True)
        if fs.count('-') != expected or bs.count('-') != expected:
            raise ArithmeticError('comparison failed at ' + speed)
        print(f'{speed:20} {fs}  {bs}  {expected}')


if __name__ == '__main__':
    certify()
