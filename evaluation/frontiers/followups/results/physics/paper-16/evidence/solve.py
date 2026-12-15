"""Exact verification of the radius bracket, directly from observations.json."""
import json
from fractions import Fraction as F
from math import isqrt
from pathlib import Path


def check(condition, message):
    if not condition:
        raise ArithmeticError(message)


def read_data():
    raw = json.loads(Path("support/observations.json").read_text(), parse_float=F)
    x, sig = map(list, zip(*raw["archive"]["obs"]))
    j = raw["apparatus_id"] - 1
    S = [[F(i == k) * sd**2 for i, sd in enumerate(sig)] for k in range(len(x))]
    for i, k, corr in raw["archive"]["links"]:
        i, k = i - 1, k - 1
        S[i][k] = S[k][i] = corr * sig[i] * sig[k]
    check(all(j == i or S[i][j] == 0 for i in range(len(x))), "apparatus row")
    y = raw["current_estimates"]
    rel = raw["relative_uncertainty_tenths_ppm"]
    sd = [F(v * w, 10**7) for v, w in zip(y, rel)]
    T = [[F(c, 100) * sd[i] * sd[k] for k, c in enumerate(row)]
         for i, row in enumerate(raw["correlation_hundredths"])]
    check((len(x), len(y), j, sig[j]) == (16, 4, 1, 160), "dimensions and row")
    return x, S, y, T, j, sig[j], sd


def coefficients(V, z):
    """Return A, h, k for (z-a1)' V^-1 (z-a1) = A a^2 - 2 h a + k.

    Eliminate V with two right hand sides (ones and z). At a pivot d
    the two transformed entries p,q contribute (q - a p)^2 / d. This
    is the symmetric block inverse formula applied one row at a time.
    """
    N = len(z)
    check(len(V) == N and all(len(row) == N for row in V), "matrix dimensions")
    check(all(V[i][k] == V[k][i] for i in range(N) for k in range(i)), "symmetry")
    M = [list(map(F, row)) + [F(1), F(v)] for row, v in zip(V, z)]
    A = h = k = F(0)
    for i, row in enumerate(M):
        d, p, q = row[i], row[-2], row[-1]
        check(d > 0, "nonpositive Schur pivot")
        A += p*p/d
        h += p*q/d
        k += q*q/d
        for other in M[i+1:]:
            f = other[i]/d
            if f:
                for col in range(i, N+2):
                    other[col] -= f*row[col]
    return A, h, k


def fit(V, z):
    A, h, k = coefficients(V, z)
    return A, h/A, k-h*h/A


def prob2(QA, delta):
    check(QA > 0 and delta >= 0, "invalid sum of squares")
    t = QA/(QA+delta)
    return t**15 * (17-15*t)**2 / 4


def show(label, value, root=False, places=18):
    """Print a lower-inclusive, upper-exclusive rational enclosure."""
    scale = 10**places
    if root:
        lo = isqrt(value.numerator*scale**2 // value.denominator)
    else:
        lo = value.numerator*scale // value.denominator

    def fixed(k):
        return f"{'-' if k < 0 else ''}{abs(k)//scale}.{abs(k)%scale:0{places}d}"

    print(f"{label:<31} [{fixed(lo)}, {fixed(lo+1)})")


def main():
    x, S, y, T, j, s, sd = read_data()
    A, m, QA = fit(S, x)
    B, n, U = fit(T, y)
    X = x[j]
    for name, value in zip(("A", "m", "QA", "B", "n", "U"), (A, m, QA, B, n, U)):
        show(name, value)

    # The minimum of the envelope lies to the left of X for all R < 1.
    DX2 = U + B*(X-n)**2
    check(U > 0 and n < m < X and (s*B*(X-n))**2 > F("1.061")**2*DX2,
          "left derivative")
    show("s D'(X)", (s*B*(X-n))**2/DX2, root=True)

    # The slope at the largest new reading is negative for all radii.
    M = max(y)
    DM2 = U + B*(M-n)**2
    check(n < M < m and A*(m-M) > F("0.19") and DM2 < 36 and X-M < 10*s
          and (s*B*(M-n))**2 < F("0.6")**2*DM2, "direction signs")

    def joint_delta(b):
        # Direct 20 by 20 fit without using the envelope or conditional formula.
        C = [b if i == j else [F(0)]*len(y) for i in range(len(x))]
        V = [row + cross for row, cross in zip(S, C)]
        V += [list(cross) + row for row, cross in zip(T, zip(*C))]
        _, _, Q20 = fit(V, x+y)
        return Q20 - QA

    zero = joint_delta([F(0)]*4)
    check(zero == U + A*B*(m-n)**2/(A+B), "zero cross-covariance fit")
    show("Delta at zero", zero)
    show("F at zero", 15*zero/(4*QA))
    show("p at zero", prob2(QA, zero), root=True)

    # A strict rational bracket for the target increase, with no F tables.
    qlo, qhi = F("159.442611646033"), F("159.442611646034")
    target2 = F(1, 400)
    check(zero < qlo and prob2(QA, qlo) > target2 > prob2(QA, qhi), "target")
    show("F at lower target bracket", 15*qlo/(4*QA))
    show("F at upper target bracket", 15*qhi/(4*QA))

    # One trial mean suffices for a bound on the entire ball.
    Rlo, Rhi = F("0.507214001661"), F("0.507214001662")
    a = F("6674266.242594095")
    Dup = F("6.816571179841")
    D2 = U + B*(a-n)**2
    check(0 < Rlo < Rhi < 1 and Rhi-Rlo == F(1, 10**12), "reported gap")
    check(Dup > 0 and Dup**2 > D2, "norm bound")
    show("D at trial mean", D2, root=True)

    def upper(R):
        return A*(a-m)**2 + (Dup+R*abs(X-a)/s)**2/(1-R*R)

    bound = upper(Rlo)
    check(bound < F("159.442611645736") < qlo, "global exclusion")
    check(prob2(QA, upper(F(1, 2))) > F("0.053")**2, "half-radius bound")
    show("Delta upper bound", bound)
    show("p at bound", prob2(QA, bound), root=True)
    show("p at half-radius bound", prob2(QA, upper(F(1, 2))), root=True)

    def witness(b, radius_limit, delta_floor, p_limit):
        r2 = coefficients(T, b)[2]/s**2
        change = joint_delta(b)
        check(Rlo**2 < r2 < radius_limit**2 < 1, "witness radius")
        check(change > delta_floor > qhi, "witness increase")
        check(prob2(QA, change) < p_limit**2 <= target2, "witness probability")
        show("radius", r2, root=True)
        show("Delta", change)
        show("F", 15*change/(4*QA))
        show("p", prob2(QA, change), root=True)
        for i in range(4):
            show(f"pairwise correlation {i+1}", b[i]/(s*sd[i]))

    print("Tight witness")
    b = list(map(F, ("7431.879185124", "2919.719589149",
                     "19396.840646751", "7503.311790865")))
    witness(b, Rhi, F("159.442611646080"), F("0.04999999999996"))
    opposite = prob2(QA, joint_delta([-v for v in b]))
    check(F("0.9266075")**2 < opposite < F("0.9266076")**2, "opposite direction")
    show("p at the opposite vector", opposite, root=True)
    print("Integer witness")
    witness([7432, 2920, 19397, 7503], F("0.507219"), F("159.44445"), F("0.049999"))
    print("All exact comparisons passed.")


if __name__ == "__main__":
    main()
