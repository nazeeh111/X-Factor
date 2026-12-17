"""Independent rectangle audit. Run python3 -B -S hessian.py.

Only Python's standard library is needed. Interval endpoints are integers in
units of 10^-48. No input, guard, endpoint or sign test uses floating point.
"""
from fractions import Fraction
from functools import lru_cache
from math import factorial, isqrt

S = 10**48
TERMS = 144
EXP_DEGREE = 40


def require(condition, reason):
    if not condition:
        raise ArithmeticError(reason)


# exp(t) for 0 <= t <= 1/2 and 2*atanh(a) for 0 <= a <= 2/3.
# The displayed remainders for the unscaled function each fit in one unit.
n = EXP_DEGREE + 1
require(2*S < 2**n * factorial(n), "exp remainder")
a = Fraction(2, 3)
n = 2*TERMS+1
require(2*S*a**n < n*(1-a*a), "log remainder")


def ceildiv(x, y):
    return -((-x)//y)


@lru_cache(maxsize=4096)
def exp_end(k):
    """Enclose S*exp(k/S). Negative arguments are handled by inversion."""
    if k < 0:
        l, h = exp_end(-k)
        return S*S//h, ceildiv(S*S, l)
    require(k <= 512*S, "exp domain")
    low = high = S
    for j in range(EXP_DEGREE, 0, -1):
        den = 1024*j*S
        low = S + low*k//den
        high = S + ceildiv(high*k, den)
    high += 1
    for _ in range(10):
        low, high = low*low//S, ceildiv(high*high, S)
    return low, high


@lru_cache(maxsize=4096)
def log_end(k):
    """Enclose S*log(k/S) using the odd series with rational argument."""
    p, t = abs(k-S), k+S
    require(k > 0 and 3*p <= 2*t, "log domain")
    low = high = 0
    pp, tt = p*p, t*t
    for j in range(2*TERMS-1, 0, -2):
        low = S//j + low*pp//tt
        high = ceildiv(S, j) + ceildiv(high*pp, tt)
    low, high = low*2*p//t, ceildiv(high*2*p, t)+1
    return (-high, -low) if k < S else (low, high)


class I:
    __slots__ = ("l", "h")

    def __init__(self, low, high):
        require(low <= high, "empty interval")
        self.l, self.h = low, high

    def __add__(self, b):
        b = interval(b)
        return I(self.l+b.l, self.h+b.h)

    __radd__ = __add__

    def __neg__(self):
        return I(-self.h, -self.l)

    def __sub__(self, b):
        return self + (-interval(b))

    def __rsub__(self, b):
        return -self + b

    def __mul__(self, b):
        b = interval(b)
        corners = self.l*b.l, self.l*b.h, self.h*b.l, self.h*b.h
        return I(min(corners)//S, ceildiv(max(corners), S))

    __rmul__ = __mul__

    def __truediv__(self, b):
        b = interval(b)
        require(b.l > 0, "denominator")
        return self * I(S*S//b.h, ceildiv(S*S, b.l))

    def exp(self):
        return I(exp_end(self.l)[0], exp_end(self.h)[1])

    def log(self):
        return I(log_end(self.l)[0], log_end(self.h)[1])

    def sqrt(self):
        require(self.l > 0, "radical")
        return I(isqrt(S*self.l), isqrt(S*self.h)+1)


def interval(x):
    if isinstance(x, I):
        return x
    if type(x) is int:
        return I(S*x, S*x)
    require(isinstance(x, (str, Fraction)), "nonrational input")
    v = Fraction(x)*S
    return I(v.numerator//v.denominator, ceildiv(v.numerator, v.denominator))


def span(low, high):
    return I(interval(low).l, interval(high).h)


# Formal series for any two chosen variables. The pure quadratic coefficients
# are half the corresponding second derivatives. The mixed one is unscaled.
MON = ((0,0), (1,0), (0,1), (2,0), (1,1), (0,2))
PRODUCTS = [[(i,j) for i,(u,v) in enumerate(MON) for j,(s,t) in enumerate(MON)
             if (u+s,v+t)==m] for m in MON]


class Series:
    def __init__(self, value, dx=0, dy=0, x2=0, xy=0, y2=0):
        self.c = tuple(map(interval, (value, dx, dy, x2, xy, y2)))

    def __add__(self, rhs):
        return Series(*(a+b for a,b in zip(self.c, lift(rhs).c)))

    __radd__ = __add__

    def __neg__(self):
        return Series(*(-a for a in self.c))

    def __sub__(self, rhs):
        return self + (-lift(rhs))

    def __rsub__(self, lhs):
        return (-self) + lhs

    def __mul__(self, rhs):
        a, b = self.c, lift(rhs).c
        return Series(*(sum(a[i]*b[j] for i,j in pairs) for pairs in PRODUCTS))

    __rmul__ = __mul__

    def __truediv__(self, rhs):
        # Solve rhs * out = self in ascending total degree.
        b, out = lift(rhs).c, []
        for v, pairs in zip(self.c, PRODUCTS):
            out.append((v - sum(b[i]*out[j] for i,j in pairs if i))/b[0])
        return Series(*out)

    def __rtruediv__(self, lhs):
        return lift(lhs)/self

    def sqrt(self):
        # Solve out^2 = self by coefficient comparison.
        out = [self.c[0].sqrt()]
        for v, pairs in zip(self.c[1:], PRODUCTS[1:]):
            out.append((v - sum(out[i]*out[j] for i,j in pairs if i and j))/(2*out[0]))
        return Series(*out)

    def exp(self):
        u = Series(0, *self.c[1:])
        return (1+u+u*u/2) * self.c[0].exp()

    def log(self):
        u = Series(0, *self.c[1:])/self.c[0]
        return u - u*u/2 + self.c[0].log()


def lift(x):
    return x if isinstance(x, Series) else Series(x)


Q = 208+span(591749,591750)/(2**20)
B23 = interval("9.5")+span(363,366)/512
R = span(2545,2548)/8192
CORNER = (1,1,0,0,1,1)


def gap(x, r, face=CORNER):
    """Build the 3x3 physical generator, then eliminate state three."""
    xe, xd, xc, xt, x12, x13 = map(lift, face)
    b13 = x13/100 + interval("1.005")
    energies = [Series(0), xe/10 + interval(".05"),
                (b13-interval(".5"))*xd + interval(".5")]
    bath = xt + interval("9.5")

    def gibbs(T):
        weights = [(-e/T).exp() for e in energies]
        return [z/sum(weights) for z in weights]

    pi = gibbs(bath)
    barriers = {(0,1):x12+interval("1.5"), (0,2):b13, (1,2):x}
    # H is minus the physical column generator.
    H = [[Series(0) for j in range(3)] for i in range(3)]
    for (i,j), barrier in barriers.items():
        for src, dest in ((i,j),(j,i)):
            rate = ((energies[src]-barrier)/bath).exp()
            H[src][src] += rate
            H[dest][src] -= rate
    a,b,c,d = [H[i][j]-H[i][2] for i in range(2) for j in range(2)]
    delta = ((a-d)*(a-d)+4*b*c).sqrt()
    slow = (a+d-delta)/2
    decay = (slow*r.log()/delta).exp()

    def evolve(initial):
        y,z = initial[0]-pi[0], initial[1]-pi[1]
        # Pf = (H-slow*I)/delta on the zero-sum subspace.
        f1, f2 = ((a-slow)*y+b*z)/delta, (c*y+(d-slow)*z)/delta
        u = decay*((r-1)*f1+y)
        v = decay*((r-1)*f2+z)
        return [1+t/p for t,p in zip((u, v, -u-v), pi)]

    cold = evolve(gibbs(xc/10 + interval(".25")))
    warm = evolve(gibbs(interval(".775")))

    def moment(z):
        return ((z/warm[1]).log()*Q).exp()

    hot = (moment(warm[0]), Series(1), moment(warm[2]))
    return sum((moment(v)-h)*p for p,v,h in zip(pi,cold,hot))/pi[0]


def report(x, digits=10):
    den = 10**digits

    def fixed(k):
        return ("-" if k<0 else "") + f"{abs(k)//den}.{abs(k)%den:0{digits}}"
    return f"[{fixed(x.l*den//S)}, {fixed(ceildiv(x.h*den,S))}]"


def curvature():
    val = gap(Series(B23,1,0), Series(R,0,1))
    xx, xy, yy = val.c[3:]
    xx, yy = 2*xx, 2*yy
    mu = interval(1)/1024
    require(min(xx.l, yy.l)>mu.h, "shifted diagonals")
    require(max(xx.h, yy.h)<4096*S, "pure derivative bounds")
    # Direct lower bound in units S^-2 for the shifted determinant.
    det = (xx.l-mu.h)*(yy.l-mu.h)-max(abs(xy.l),abs(xy.h))**2
    require(det>0, "shifted determinant")
    print("Closed rectangle certified over the entire dyadic order strip in one box")
    for label, bounds in zip(("G_BB","G_Br","G_rr"),(xx,xy,yy)):
        print(label,report(bounds))
    k = det*10**10//(S*S)
    print(f"det(Hessian - I/1024) >= {k//10**10}.{k%10**10:010d}")


def check_projection():
    """Verify all six signs in an eight-dimensional region around the face."""
    width = S//1024
    require(1024*width == S, "unit grid")
    box = [I(S-width,S) if endpoint else I(0,width) for endpoint in CORNER]
    print("Derivatives within 1/1024 of each fixed coordinate, full B23 and r rectangle")
    for i in (0,2,4):
        face = box.copy()
        face[i] = Series(face[i],1,0)
        face[i+1] = Series(face[i+1],0,1)
        data = gap(Series(B23), Series(R), face)
        for j,d in enumerate(data.c[1:3], start=i):
            require((d.h < 0 if CORNER[j] else d.l > 0), f"sign of G_X{j}")
            print(f"G_X{j}", report(d))


if __name__ == "__main__":
    curvature()
    check_projection()
