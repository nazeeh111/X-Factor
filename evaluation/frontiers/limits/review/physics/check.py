"""Small pretrial check of public chains. No search over new temperature pairs."""
from fractions import Fraction as Q
from itertools import combinations
from math import ceil, floor, log


def require(condition, why):
    if not condition:
        raise ArithmeticError(why)


class I:
    """Closed interval with exact rational endpoints."""
    def __init__(self, a, b=None):
        self.l, self.h = Q(a), Q(a if b is None else b)
        require(self.l <= self.h, "reversed interval")

    def __add__(self, other):
        z = box(other)
        return I(self.l + z.l, self.h + z.h)

    __radd__ = __add__

    def __neg__(self):
        return I(-self.h, -self.l)

    def __sub__(self, other):
        return self + (-box(other))

    def __rsub__(self, other):
        return box(other) - self

    def __mul__(self, other):
        z = box(other)
        products = [x*y for x in (self.l, self.h) for y in (z.l, z.h)]
        return I(min(products), max(products))

    __rmul__ = __mul__

    def __truediv__(self, other):
        z = box(other)
        require(z.l*z.h > 0, "possible division by zero")
        return self * I(1/z.h, 1/z.l)

    def __repr__(self):
        def render(n):
            d, r = divmod(abs(n), 10**14)
            return ("-" if n < 0 else "") + f"{d}.{r:014d}"
        return f"[{render(floor(self.l*10**14))}, {render(ceil(self.h*10**14))}]"


def box(x):
    return x if isinstance(x, I) else I(x)


def exp_neg(x):
    # Last two alternating sums bound exp(-x), as the omitted terms decrease.
    require(0 <= x <= 15, "exponential range")
    s = term = Q(1)
    for k in range(1, 98):
        term *= -Q(x)/k
        s += term
    d = 10**27
    return I(Q(floor(d*s), d), Q(ceil(d*(s-term)), d))


def root10(z):
    # Enclose the positive tenth root, needed only at h=1/10.
    def down(x):
        a, b = 0, 10**20+1
        while b-a > 1:
            m = (a+b)//2
            if m**10*x.denominator <= 10**200*x.numerator:
                a = m
            else:
                b = m
        return a
    require(0 < z.l <= z.h <= 1, "invalid bath factor")
    return I(Q(down(z.l), 10**20), Q(down(z.h)+1, 10**20))


def check_margins(A, q, closure):
    scores, switches = [], []
    for i, j, k in combinations(range(4), 3):
        # A = M^T. Recover original downward rates.
        a, b, d = A[j][i], A[k][i], A[k][j]
        z, r = q[j]/q[i], q[k]/q[i]
        K = (b + d) / (a * (1 + z))
        hi = a*(1-z) - b*(1+r/2) + d*(1+q[k]/(2*q[j]))
        lo = d - b*z
        identity = hi - ((I(2)/(1+z) + r/(2*z))*lo + a*(1-z)*(1-K))
        require(identity.l <= 0 <= identity.h, "residual identity")
        require(K.l > 1 or K.h < 1, "branch uncertain")
        switches.append("H" if K.l > 1 else "L")
        scale = I(max(x.l for x in (a,b,d)), max(x.h for x in (a,b,d)))
        scores.append((hi if K.l > 1 else lo)/scale)
    if closure:
        # The auxiliary closed box includes epsilon=0 where R_234=epsilon/4.
        require(min(s.l for s in scores[:3]) > 0 and scores[3].l == 0, "closure")
    else:
        require(min(s.l for s in scores) > 0, "triplet passed")
    print("branches", "".join(switches), "margins", scores)
    return min(s.l for s in scores)


def cross(u, v):
    return [u[i-2]*v[i-1] - u[i-1]*v[i-2] for i in range(3)]


def dot(u, v):
    return sum(x*y for x, y in zip(u, v))


def slow(A, q, brackets):
    # On differences g_i=f_i-f_1, i=2,3,4, the eigenproblem is B g=lambda g.
    # A annihilates constants. Three sign changes isolate all nonzero roots.
    B = [[A[i][j]-A[0][j] for j in range(1,4)] for i in range(1,4)]

    def rows(lam):
        return [[v-lam if i == j else v for j,v in enumerate(row)]
                for i,row in enumerate(B)]

    def det(lam):
        u, v, w = rows(lam)
        return dot(cross(u,v), w)

    prev = Q(0)
    for j, (a,b) in enumerate(brackets):
        a, b = Q(a), Q(b)
        require(a < b < prev and (det(a)*det(b)).h < 0, "root brackets")
        prev = a
        if not j:
            interval = I(a,b)
    u, v, w = rows(interval)
    g = [I(0)] + cross(u, w)
    # Centering fixes the additive constant. Nonzero mean proves cross != 0.
    mu = dot(g,q)/sum(q)
    f = [1 - gi/mu for gi in g]
    require(f[0].l > f[3].h and f[3].l > f[2].h and f[2].l > f[1].h,
            "wrong slow-vector order")
    return f


def check_cutoff(n, q, f):
    # x_i = s n_i for s>0. Bound Z^2 b'(t)/(s exp(-t x_3)) for t >= 1/10.
    _, w2, w3, w4 = map(root10,q)
    a, b, c, d, e, g = [(f[i]-f[j])*(n[j]-n[i])
                         for i,j in combinations(range(4), 2)]
    base = a*(w2/w3) + b + d*w2
    extra = (w4/w3)*(c + e*w2 + g*w3)
    lower = base.l + min(0,extra.l)
    require(lower > 0, "cutoff derivative inconclusive")
    print("uniform scaled derivative lower bound, rounded down", floor(10**7*lower)/10**7)


def case(name, n, D, weights, brackets, family=False):
    print(name)
    q, wh, wc = weights
    require(all(1 > wh[i].h and wh[i].l > wc[i].h and wc[i].l > q[i].h
                and q[i].l > 0 for i in range(1,4)), "temperature order")
    A = [[I(0) for _ in n] for _ in n]
    for (i,j), d in zip(combinations(range(4),2), D):
        require(box(d).l > 0, "nonpositive conductance")
        A[i][j], A[j][i] = q[j]*d, q[i]*d
        A[i][i] -= A[i][j]
        A[j][j] -= A[j][i]
    require(q[3].h < exp_neg(6).l and wh[1].l**10 > q[1].h,
            "published temperatures or span reached a new regime")
    m = check_margins(A,q,family == "closure")
    f = slow(A,q,brackets)
    print("slow vector", f)
    check_cutoff(n,q,f)
    if family:
        if family != "closure":
            require(m >= Q(".001"), "family margin")
        return
    bh, bc = dot(f,wh)/sum(wh), dot(f,wc)/sum(wc)
    require(bc.h < bh.l and bh.h < 0, "no certified reversal")
    gap = 1-bh/bc
    print("b(h), b(c), G", bh, bc, gap)
    print("x4, h, c (display only)", *[f"{x:.12g}" for x in
          (-log(q[3].l), log(wh[1].l)/log(q[1].l), log(wc[1].l)/log(q[1].l))])
    if name == "Petkov Prop. 4":
        require(Q(".00102316") <= m <= Q(".00102318") and
                Q("-.1759821412") <= bh.l and bh.h <= Q("-.1759821409") and
                Q("-.1781358067") <= bc.l and bc.h <= Q("-.1781358064") and
                Q(".01208") < gap.l and gap.h < Q(".01210"), "data mismatch")


def powers(n,*bases):
    return [[I(z**i) for i in n] for z in bases]


def main():
    n = (0,1,13,150)
    D = list(map(Q, ".01646 2.504 2.648 29.12 2.928 3.044".split()))
    w = powers(n, Q(19,21), Q(499,500), Q(179,180))
    case("Petkov Prop. 4", n, D, w,
         [("-1.2199282300","-1.2199282299"),(-7,-6),(-37,-36)])
    e = tuple(map(Q, ("0",".1","1.302","15")))
    ew = [[exp_neg(t*x) for x in e] for t in (1,Q(1,50),Q(1,18))]
    case("Petkov Thm. 3", e,D,ew,
         [("-1.218899696","-1.218899693"),(-7,-6),(-37,-36)])
    n0 = (0,1,2,64)
    eps = Q(1,10**6)
    case("Petkov Thm. 1, epsilon=1e-6", n0, [1+eps,Q(5,3),2,102,3,3+eps],
         powers(n0,Q(1,2),Q(255,256),Q(127,128)),
         [("-2.136610421","-2.136608919"),(-5,-4),(-80,-70)])
    ebox = I(0,eps)
    case("Petkov Thm. 1 closure, 0 <= epsilon <= 1e-6",
         n0,[1+ebox,Q(5,3),2,102,3,3+ebox],
         powers(n0,Q(1,2),Q(255,256),Q(127,128)),
         [("-2.1367","-2.1365"),(-5,-4),(-80,-70)],"closure")
    r = Q(1,16)**64
    mu = 2*(125+1024*r)/(15*(273+256*r))
    D0 = [Q(47,48)-mu-112*r/25, Q(3,2)-3*mu/2-128*r/25,
          Q(31,20)-15*mu/8,16,Q(48,5),Q(128,5)]
    case("Omega", n0, D0, powers(n0,Q(1,16),Q(1023,1024),Q(127,128)),
         [("-1.0000000001","-.9999999999"),("-2.3","-2"),("-2.7","-2.31")])
    case("Control family, Prop. 4 parameters except d12 doubled continuously",
         n,[I(D[0],2*D[0])]+D[1:],w, [("-1.3","-1.17"),(-7,-5),(-38,-34)],True)
    # A one-triplet boundary test. This is not a four-state witness.
    for d in (Q(".5005"),Q(".5005001")):
        a, b, z, r = Q(1), Q(".9995"), Q(".5"), Q(".25")
        K = (b+d)/(a*(1+z))
        low = d - b*z
        high = a*(1-z) - b*(1+r/2) + d*(1+r/(2*z))
        require(low < Q(".001") < high and K >= 1, "switch check")
        print("isolated triplet K, R_low, R_high", K, low, high)
    for label, badD, badW, error in (
        ("equal preparation temperatures", D, (w[0],w[1],w[1]), "temperature order"),
        ("zero 234 residual", D[:5]+[D[4]], w, "triplet passed"),
    ):
        try:
            case("Negative control, " + label, n, badD, badW, [])
        except ArithmeticError as exc:
            require(str(exc) == error, "unexpected failure")
            print("Rejected as expected")
        else:
            raise ArithmeticError("missed exclusion")
    print("PASS")


if __name__ == "__main__":
    main()
