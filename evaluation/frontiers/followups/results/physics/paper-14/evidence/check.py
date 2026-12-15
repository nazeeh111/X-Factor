"""Exact arithmetic for the Gaussian sensitivity calculation. Run from the project root."""
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
import json


def data():
    raw = json.loads(Path("support/observations.json").read_text(), parse_float=F)
    x, sig = map(list, zip(*raw["archive"]["obs"]))
    y = raw["current_estimates"]
    j = raw["apparatus_id"] - 1
    n, p = len(x), len(y)
    assert (n, p, j, sig[j]) == (16, 4, 1, 160)
    S = [[F(sig[i]**2 if i == k else 0) for k in range(n)] for i in range(n)]
    for i, k, rho in raw["archive"]["links"]:
        S[i-1][k-1] = S[k-1][i-1] = rho * sig[i-1] * sig[k-1]
    assert all(k == j or S[j][k] == 0 for k in range(n))
    tau = [F(z*t, 10_000_000) for z, t in zip(y, raw["relative_uncertainty_tenths_ppm"])]
    T = [[F(rho,100) * tau[i] * tau[k] for k, rho in enumerate(row)]
         for i, row in enumerate(raw["correlation_hundredths"])]
    return x, S, j, sig[j], y, T, tau


def coeff(z, V):
    """Exact A, B, C with (z-u*1)' V^-1 (z-u*1) = A*u^2 - 2*B*u + C.

    Eliminate the first row and column of each residual covariance,
    retaining the transformed ones and observation vectors.
    """
    n = len(z)
    assert len(V) == n and all(len(row) == n for row in V)
    assert all(V[k][i] == V[i][k] for i in range(n) for k in range(i))
    rows = [list(map(F, row)) + [F(1), F(zi)] for row, zi in zip(V, z)]
    A = B = C = F(0)
    for k, row in enumerate(rows):
        pivot = row[k]
        assert pivot > 0, "covariance must be positive definite"
        w, h = row[-2:]
        A += w*w / pivot
        B += w*h / pivot
        C += h*h / pivot
        for i in range(k+1, n):
            if rows[i][k]:
                f = rows[i][k] / pivot
                for m in range(k, n+2):
                    rows[i][m] -= f * row[m]
    return A, B, C


def fit(z, V):
    A, B, C = coeff(z, V)
    return A, B/A, C - B*B/A


def joint(S, j, T, b):
    upper = [row + (list(b) if i == j else [0]*len(b)) for i, row in enumerate(S)]
    lower = [[v if k == j else 0 for k in range(len(S))] + row for v, row in zip(b,T)]
    return upper + lower


def tail_square(QA, D):
    """Squared F(4,15) upper tail for F = (15/4)*D/QA."""
    assert QA > 0 and D >= 0
    t = QA/(QA+D)
    return t**15 * (17 - 15*t)**2 / 4


def root_bounds(q, digits=32):
    """Rational lower and upper bounds for sqrt(q), width 10^(-digits)."""
    assert q >= 0
    unit = 10**digits
    lower = isqrt(q.numerator*unit*unit // q.denominator)
    a, b = F(lower, unit), F(lower+1, unit)
    assert a*a <= q < b*b
    return a, b


def fixed(x, digits=25):
    """Round a rational downward."""
    unit = 10**digits
    v = x.numerator*unit//x.denominator
    q, r = divmod(abs(v), unit)
    return ("-" if v < 0 else "") + f"{q}.{r:0{digits}d}"


def root_fixed(q, digits=25):
    return fixed(root_bounds(q, digits)[0], digits)


def verify():
    if not __debug__:
        raise RuntimeError("Please run with assertions enabled")
    x, S, j, s, y, T, tau = data()
    A, m, QA = fit(x, S)
    E, n, K = fit(y, T)
    assert n < m < x[j] and K > 0
    # Equivalent to a'(x_j)>1/s, since both sides are positive.
    assert (s*E*(x[j]-n))**2 > K + E*(x[j]-n)**2
    print("Values truncated downward to 25 places, unless labeled otherwise.")
    for key, value in [("A",A), ("m",m), ("QA",QA), ("E",E), ("n",n), ("K",K)]:
        print(key, fixed(value))
    print("sigma_new", *map(fixed,tau))

    # Threshold for the increase in Q. No floating-point quantile needed.
    Dlo = F("159.442611646033948877")
    Dhi = F("159.442611646033948878")
    target2 = F(1,400)
    assert tail_square(QA,Dlo) > target2 > tail_square(QA,Dhi)
    print("D critical bracket, tail probabilities", root_fixed(tail_square(QA,Dlo)),
          root_fixed(tail_square(QA,Dhi)))

    L = F("0.50721400166168308173")
    U = F("0.50721400166168308174")
    assert 0 < L < U < 1 and U-L == F(1,10**20)
    trial = F("6674266.242594095")
    a2 = K + E*(trial-n)**2
    aup = F("6.81657117984071983445435")
    assert aup > 0 and a2 < aup**2
    e = abs(x[j]-trial)/s
    Hup = A*(trial-m)**2 + (aup + L*e)**2/(1-L**2)
    assert Hup < F("159.442611646033948876") < Dlo
    assert tail_square(QA,Hup) > target2
    print("trial mean, a^2, |d|, excess of archive Q", fixed(trial), fixed(a2),
          fixed(e), fixed(A*(trial-m)**2))
    print("bound on D at L, corresponding F and tail", fixed(Hup), fixed(15*Hup/(4*QA)),
          root_fixed(tail_square(QA,Hup)))

    # Shorter independent trial at the lower precision of the integer witness.
    short_R, short_u, short_a = map(F, [".507214", "6674266.24", "6.816558734"])
    assert K + E*(short_u-n)**2 < short_a**2
    short_d = abs(x[j]-short_u)/s
    short_H = A*(short_u-m)**2 + (short_a+short_R*short_d)**2/(1-short_R**2)
    assert short_H < F("159.442611") < Dlo
    print("short bound on D", fixed(short_H))

    def evaluate(b, label):
        r2 = coeff(b, T)[2]/s**2
        assert 0 <= r2 < 1
        _, mean, q = fit(x+y, joint(S,j,T,b))
        change = q-QA
        p2 = tail_square(QA,change)
        print(label)
        print("  r, mean, Q20", root_fixed(r2), fixed(mean), fixed(q))
        print("  D, F, p", fixed(change), fixed(15*change/(4*QA)), root_fixed(p2))
        print("  correlations", *(fixed(F(bi)/(s*t)) for bi,t in zip(b,tau)))
        return r2, change, p2

    r0, d0, p0 = evaluate([0]*len(y), "Zero cross-covariance")
    assert r0 == 0 and F(".48630")**2 < p0 < F(".48631")**2
    assert d0 == K + A*E*(m-n)**2/(A+E)
    b = list(map(F, ["7431.879185123771230", "2919.719589148678342",
                     "19396.840646746379021", "7503.311790864801725"]))
    r2, change, p2 = evaluate(b, "Refined witness")
    assert L**2 < r2 < U**2 and change > Dhi and p2 < target2
    # A short witness with a larger margin, and a one-unit near miss.
    ri, di, pi = evaluate([7432,2920,19397,7503], "Integer witness")
    assert L**2 < ri < F(".507219")**2 and di > Dhi and pi < F(".049999")**2
    assert F(".507219")-short_R == F(".000005")
    rn, dn, pn = evaluate([-7432,-2920,-19397,-7503], "Sign reversal")
    assert rn == ri and dn < Dlo and F(".92660")**2 < pn < F(".92661")**2
    rm, dm, pm = evaluate([7432,2920,19396,7503], "One-unit change")
    assert rm < L**2 and dm < Dlo and pm > target2
    print("PASS. Strict bracket on the minimum radius:", fixed(L,20), fixed(U,20))


if __name__ == "__main__":
    verify()
