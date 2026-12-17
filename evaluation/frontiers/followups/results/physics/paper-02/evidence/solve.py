"""Exact replay of the covariance threshold certificate. Python 3.9+."""
from fractions import Fraction as Rat
from math import isqrt
from pathlib import Path
import json

# Every finite decimal in this block is exact.
LOW = Rat("0.507214001661683081")
HIGH = Rat("0.507214001661683082")
TRIAL = Rat("6674266.2425941")
CUT = Rat("355.1213658690028242")
B = list(map(Rat, ("7431.879185123771232", "2919.719589148678343",
                   "19396.840646746379026", "7503.311790864801726")))
SIMPLE = list(map(Rat, (7432, 2920, 19397, 7503)))
CRIT2 = Rat(1, 400)


def check(ok, what):
    if not ok:
        raise ValueError(what)


def lower(x, places=23, root=False):
    """Print x or sqrt(x) rounded down, with error below one last unit."""
    scale = 10**places
    if root:
        k = isqrt(x.numerator * scale**2 // x.denominator)
    else:
        k = x.numerator * scale // x.denominator
    return ("-" if k < 0 else "") + "%d.%0*d" % (abs(k)//scale, places, abs(k)%scale)


def inputs():
    # parse_float=Rat receives the decimal tokens themselves
    data = json.loads(Path("support/observations.json").read_text(), parse_float=Rat)
    obs = data["archive"]["obs"]
    x = [Rat(v) for v, u in obs]
    sd = [Rat(u) for v, u in obs]
    j = data["apparatus_id"] - 1
    S = [[Rat(0)]*len(x) for _ in x]
    for i, u in enumerate(sd):
        S[i][i] = u*u
    for i1, k1, rho in data["archive"]["links"]:
        i, k = i1-1, k1-1
        S[i][k] = S[k][i] = rho*sd[i]*sd[k]
    y = list(map(Rat, data["current_estimates"]))
    e = [v*t/10**7 for v, t in zip(y, data["relative_uncertainty_tenths_ppm"])]
    T = [[c*e[i]*e[k]/100 for k, c in enumerate(row)]
         for i, row in enumerate(data["correlation_hundredths"])]
    check((len(x), len(y), j, sd[j]) == (16, 4, 1, 160), "dimensions and lineage")
    check(all(v == 0 for i, v in enumerate(S[j]) if i != j), "archive row")
    return x, S, j, sd[j], y, T, e


def reduce_cov(V, *columns):
    """LDL^T elimination. Return diagonal pivots and the L^{-1} columns."""
    n = len(V)
    check(all(len(row) == n for row in V), "shape")
    check(all(V[i][k] == V[k][i] for i in range(n) for k in range(i)), "symmetry")
    rows = [list(row) + [v[i] for v in columns] for i, row in enumerate(V)]
    for i, row in enumerate(rows):
        check(row[i] > 0, "positive pivot")
        for k in range(i+1, n):
            if rows[k][i]:
                f = rows[k][i]/row[i]
                rows[k] = [v - f*w for v, w in zip(rows[k], row)]
    return [row[i] for i, row in enumerate(rows)], *zip(*(row[n:] for row in rows))


def fit(z, V):
    """For residuals z-mu*1 the squared norm is q + w*(mu-m)**2."""
    p, a, b = reduce_cov(V, [Rat(1)]*len(z), z)
    w = sum(ai**2/pi for ai, pi in zip(a, p))
    m = sum(ai*bi/pi for ai, bi, pi in zip(a, b, p))/w
    q = sum((bi - m*ai)**2/pi for ai, bi, pi in zip(a, b, p))
    check(w > 0 and q > 0, "nonconstant data")
    return q, w, m


def tail2(qa, q):
    check(q >= qa > 0, "increment sign")
    t = qa/q
    return t**15*(17 - 15*t)**2/4


def show(label, qa, q):
    print(label, "Q =", lower(q), "F =", lower(15*(q-qa)/(4*qa)),
          "p =", lower(tail2(qa, q), root=True))


def verify():
    x, S, j, s, y, T, e = inputs()
    qa, w, m = fit(x, S)
    qt, v, h = fit(y, T)
    print("Displays rounded down with error < 1 unit of the last place.")
    print("archive Q, weight, mean:", *(lower(t) for t in (qa, w, m)))
    print("current Q, weight, mean:", *(lower(t) for t in (qt, v, h)))

    # D'(x_j)>1/s. This checks the smooth contact argument.
    dx = qt + v*(x[j]-h)**2
    check(x[j] > max(h, m) and (s*v*(x[j]-h))**2 > dx, "left derivative")
    print("s D'(x_j) =", lower((s*v*(x[j]-h))**2/dx, root=True))

    def joint(b, label):
        cross = [b if i == j else [Rat(0)]*4 for i in range(16)]
        V = [a+r for a, r in zip(S, cross)] + [list(c)+t for c, t in zip(zip(*cross), T)]
        q, _, mu = fit(x+y, V)  # direct full 20-by-20 solve
        p, f, g = reduce_cov(T, b, [yi-mu for yi in y])
        r2 = sum(fi**2/pi for fi, pi in zip(f, p))/s**2
        check(0 <= r2 < 1, "radius")
        # Cross-check the conditional identity at this fitted joint mean.
        a = (x[j]-mu)/s
        ud = sum(fi*gi/pi for fi, gi, pi in zip(f, g, p))/s
        d2 = qt + v*(mu-h)**2
        check(q == qa + w*(mu-m)**2 + d2 - a*a + (ud-a)**2/(1-r2),
              "full and conditional objectives disagree")
        show(label, qa, q)
        print("  radius =", lower(r2, root=True), "joint mean =", lower(mu))
        return r2, q

    def bound(R, z, K):
        """Prove H_R(z)<K by isolating the only square root."""
        A = qa + w*(z-m)**2
        D2 = qt + v*(z-h)**2
        a = (x[j]-z)/s
        L = (K-A)*(1-R**2) - D2 - (R*a)**2
        gap = L**2 - 4*(R*a)**2*D2
        check(0 <= R < 1 and L > 0 and gap > 0, "envelope below cut")
        print("  L =", lower(L), "squared slack =", lower(gap, 30))
        return L, gap

    _, q0 = joint([Rat(0)]*4, "zero")
    check(Rat("0.486")**2 < tail2(qa, q0) < Rat("0.487")**2, "baseline tail")
    check(0 < LOW < HIGH < 1 and HIGH-LOW == Rat(1, 10**18), "bracket")

    show("cut", qa, CUT)
    L, gap = bound(LOW, TRIAL, CUT)
    check(L > 55 and gap > Rat("1.7e-14"), "envelope margins")
    check(tail2(qa, CUT) - CRIT2 > Rat("1.09e-20"), "cut below critical Q")
    print("  p^2 - 1/400 =", lower(tail2(qa, CUT)-CRIT2, 30))

    r2, q = joint(B, "witness")
    check(LOW**2 < r2 and HIGH**2-r2 > Rat("1.34e-19"), "radius margin")
    check(CRIT2 - tail2(qa, q) > Rat("5.5e-21"), "crossing margin")
    print("  1/400 - p^2 =", lower(CRIT2-tail2(qa, q), 30))
    print("  HIGH^2 - r^2 =", lower(HIGH**2-r2, 30))
    print("  correlations =", *(lower(bi/(s*ei), 12) for bi, ei in zip(B, e)))

    print("contact mean bound")
    bound(HIGH, TRIAL, CUT + Rat("1e-15"))
    eps = Rat("0.000002")
    check(w*eps**2 > Rat("1e-15") and max(y) < TRIAL-eps < TRIAL+eps < x[j],
          "contact mean and signs")

    # Same size, wrong direction.
    rneg, qneg = joint([-a for a in B], "negated")
    check(r2 == rneg and tail2(qa, qneg) > CRIT2, "direction control")

    # A second, low-precision certificate for quick hand checks.
    coarse = Rat("355.121")
    show("coarse cut", qa, coarse)
    bound(Rat("0.50721"), Rat(6674266), coarse)
    check(tail2(qa, coarse) > CRIT2, "coarse lower bound")
    ri, qi = joint(SIMPLE, "integer")
    check(ri < Rat("0.50722")**2 and tail2(qa, qi) < CRIT2, "integer alternative")
    print("All certificate checks passed.")


if __name__ == "__main__":
    verify()
