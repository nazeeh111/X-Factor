"""Independent fixed-point interval check of the two endpoint signs at the stated face.

Run with python3 -B -S check_contact.py. No imports from the submitted calculation.
Poisson uniformization of the full generator replaces both spectral decompositions.
The lower bound *on the rectangle* uses the submitted curvature hypotheses.
"""
from fractions import Fraction as Q
from math import factorial, isqrt

S = 10**90


def require(ok):
    if not ok:
        raise ArithmeticError("enclosure check failed")


def ceil(n, d):
    return -((-n)//d)


class I:
    """Bounds in units of 1/S, stored as signed integers."""
    def __init__(self, lo, hi):
        require(isinstance(lo, int) and isinstance(hi, int) and lo <= hi)
        self.lo, self.hi = lo, hi

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __add__(self, other):
        b = box(other)
        return I(self.lo+b.lo, self.hi+b.hi)

    __radd__ = __add__

    def __sub__(self, other):
        return self + (-box(other))

    def __rsub__(self, other):
        return -self + other

    def __mul__(self, other):
        b = box(other)
        p = [x*y for x in (self.lo, self.hi) for y in (b.lo, b.hi)]
        return I(min(p)//S, ceil(max(p), S))

    __rmul__ = __mul__

    def __truediv__(self, other):
        b = box(other)
        require(b.lo > 0)
        return self * I(S*S//b.hi, ceil(S*S, b.lo))

    def __rtruediv__(self, other):
        return box(other)/self

    def __lt__(self, other):
        return self.hi < box(other).lo

    def sqrt(self):
        require(self.lo > 0)
        return I(isqrt(self.lo*S), isqrt(self.hi*S)+1)

    def bounds(self, unit="1e-32"):
        step = box(unit)
        require(step.lo == step.hi > 0)
        return f"[{self.lo//step.lo}, {ceil(self.hi, step.lo)}] × {unit}"


def box(x):
    if isinstance(x, I):
        return x
    a = Q(x)*S
    return I(a.numerator//a.denominator, ceil(a.numerator, a.denominator))


def exp(x):
    # exp(t) = sum through degree 72 + remainder, |t|<=1. Remainder <= 3/73!.
    t = box(x)/128
    require(-box(1) < t < 1 and 3*S < factorial(73))
    acc = box(1)
    for k in range(72, 0, -1):
        acc = 1 + acc*t/k
    acc = acc + I(-1, 1)
    for _ in range(7):
        acc = acc*acc
    return acc


def log(x):
    a = (x-1)/(x+1)
    bound = Q(3, 5)
    require(-box(bound) < a < bound and 2*S*bound**461 < 461*(1-bound**2))
    acc = box(0)
    t = a*a
    for k in range(459, 0, -2):
        acc = box(Q(1, k)) + t*acc
    return 2*a*acc + I(-1, 1)


E = [box(x) for x in (0, ".15", "1.015")]
bath = box("9.5")
C0 = box("10.2115377667033283728773426174")
r0 = box(".310825897140421252534569254386")
q0 = box("208.564336067119053187565962")
q1 = box("208.564336067119053187565963")
qstrip = I(q0.lo, q1.hi)
mu = box(Q(1, 1024))
radius = box("1e-10")
jitter = I(-radius.hi, radius.hi)


def gibbs(T):
    w = [exp(-e/T) for e in E]
    return [z/sum(w) for z in w]


pi = gibbs(bath)


def dynamics(C, r):
    # Direct column rates. With one zero eigenvalue the squared rate gap equals
    # 2 tr(R²) - (tr R)². No eigenvectors enter the calculation.
    R = [[box(0) for _ in E] for _ in E]
    for i, j, B in ((0, 1, box("2.5")), (0, 2, E[2]), (1, 2, C)):
        for a, b in ((i, j), (j, i)):
            require(B.lo >= E[b].hi)
            R[a][b] = exp((E[b]-B)/bath)
            R[b][b] -= R[a][b]
    tr = sum(R[i][i] for i in range(3))
    tr2 = sum(R[i][j]*R[j][i] for i in range(3) for j in range(3))
    tau = -log(r)/(2*tr2-tr*tr).sqrt()
    P = [[x/2+int(i == j) for j, x in enumerate(row)] for i, row in enumerate(R)]
    return tau, P


def propagate(T, tau, P):
    # P=I+R/2 is stochastic. Terms after n=100 in each component of the
    # unnormalized expansion are bounded by sum_{k>=101} 3^k/k!.
    x = 2*tau
    require(box(0) < x < 3 and S*3**101*102 < factorial(101)*99)
    term = gibbs(T)
    total = term
    for n in range(1, 101):
        term = [x*sum(z*w for z, w in zip(row, term))/n for row in P]
        total = [y+z for y, z in zip(total, term)]
    decay = exp(-x)
    p = [decay*(z + I(0, 1)) for z in total]
    require(all(box(0) < z for z in p) and sum(p).lo <= S <= sum(p).hi)
    return [z/w for z, w in zip(p, pi)]


def gap(C, r, q):
    tau, P = dynamics(C, r)
    v, u = [propagate(box(T), tau, P) for T in (".25", ".775")]
    require(v[2] < u[2] < u[0] < v[0] < u[1] and u[0] < v[1] < u[1])
    def power(z):
        return exp(q*log(z/u[1]))
    return sum(w*(power(y)-power(z)) for w, y, z in zip(pi, v, u))/pi[0]


def main():
    require(box(208+Q(591749, 2**20)) < qstrip < 208+Q(591750, 2**20))
    bx, rr = C0+jitter, r0+jitter
    require(bath+Q(363, 512) < bx < bath+Q(366, 512))
    require(box(Q(2545, 8192)) < rr < Q(2548, 8192))
    tau, _ = dynamics(bx, rr)
    require(box("10.211537766603") < bx < "10.211537766804")
    require(box(".310825897040") < rr < ".310825897241")
    # Refine the time enclosure to limit dependency in the trace identity.
    times = []
    for i in range(16):
        a = bx.lo+(bx.hi-bx.lo)*i//16
        b = bx.lo+(bx.hi-bx.lo)*(i+1)//16
        times.append(dynamics(I(a, b), rr)[0])
    tau = I(min(t.lo for t in times), max(t.hi for t in times))
    require(box("1.165939883715") < tau < "1.165939884382")
    print("time range conditional on contact radius", tau.bounds("1e-12"))
    low, high, strip = [gap(C0, r0, q) for q in (q0, q1, qstrip)]
    print("center, lower order", low.bounds())
    print("center, upper order", high.bounds())
    print("center, bracket", strip.bounds())
    require(box("1.09e-27") < low and high < "-1.20e-27")
    require(2*strip < mu*radius*radius)
    h = box("1e-22")
    require(h < radius)
    error = 2048*h*I(-S, S)
    dx = (gap(C0+h, r0, q0)-gap(C0-h, r0, q0))/(2*h) + error
    dy = (gap(C0, r0+h, q0)-gap(C0, r0-h, q0))/(2*h) + error
    min_bound = low - (dx*dx + dy*dy)/(2*mu)
    require(box("1.09e-27") < min_bound)
    print("lower bound assuming the two curvature bounds", min_bound.bounds())
    print("PASS")


if __name__ == "__main__":
    main()
