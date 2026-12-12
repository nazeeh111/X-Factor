"""Exact-rational support for the heating KL inequality in REVIEW.md.

Run: python3 -B -S rounding_proof.py. All comparisons use rational arithmetic.
Only the decimal display of a proven bound uses floating point.
"""
from fractions import Fraction as F


def require(ok, why):
    if not ok:
        raise ArithmeticError(why)


def exp_bounds(t):
    """Enclose exp(t) using a positive Taylor series and geometric tail."""
    if t < 0:
        lo, hi = exp_bounds(-t)
        return 1/hi, 1/lo
    term = acc = F(1)
    for n in range(1, 41):
        term *= t / n
        acc += term
    # After degree 40, the ratio AFTER the first omitted term is <= t/42.
    require(t < 42, "Taylor range")
    return acc, acc + term*t/41/(1-t/42)


def low(t):
    return exp_bounds(t)[0]


def high(t):
    return exp_bounds(t)[1]


def proof():
    # Outer rectangular bounds from independently rounding the printed
    # Fig. 4 inputs with E1 fixed, and E3 <= B13. All temperatures are positive.
    e_min, e_max = F(".05"), F(".15")
    d_min, d_max = F(".5"), F("1.015")
    c_min, c_max = F(".25"), F(".35")
    h_min, h_max = F(".775"), F(".785")
    t_min, t_max = F("9.5"), F("10.5")
    b12_min, b12_max = F("1.5"), F("2.5")
    b13_min, b13_max, b23_min = F("1.005"), F("1.015"), F("9.5")
    require(0 < e_min <= e_max < d_min and 0 < c_min <= c_max < h_min <= h_max < t_min,
            "Gibbs chord domain")
    # The secant slope increases when either inverse temperature increases.
    # At their maximal values its numerator increases with E2 and its
    # denominator decreases. The E3 derivative changes sign only from - to +.
    a, b = 1/h_min, 1/c_min
    require(b * low(-(b-a)*e_max) > a, "E2 monotonicity")
    h0, h1 = exp_bounds(-a*e_max)
    c0, c1 = exp_bounds(-b*e_max)
    z_bound = F("1.366")
    for d in (d_min, d_max):
        g0, g1 = exp_bounds(-a*d)
        B0, B1 = exp_bounds(-b*d)
        num = h1-c0+g1-B0
        den = g0-B1+g0*c0-B1*h1
        require(0 < num < z_bound * den, "energy endpoint")
        print(f"secant at E2={e_max}, E3={d}, upper bound approximately {float(num/den):.14f}")
    # The two eigenvector slopes straddle [0, 1.45]. These inequalities
    # bound Q(z)=det(x,Hx) for x=(z,1-z,-1) at zero and at z=1.45.
    require(b13_max < b23_min-e_max, "positive quadratic coefficient")
    require(b12_min-e_max > b13_max-d_min, "Q(0) negative")
    z = F("1.45")
    A = low(-b12_max/t_min)
    B = high(-b13_min/t_max)
    C = high(-b23_min/t_max)
    W = high(d_max/t_min)
    require(1 < z_bound < z < 2 and W > 1, "relaxed coefficients")
    q_hi = A*(1-2*z) + B*(z-1)*(z+W) + C*z*(1-z+W)
    require(q_hi < -F(".0235"), "upper root too small")
    print(f"Q({z}) upper bound approximately {float(q_hi):.14f}")
    # R = (pi3(Th)-pi3(Tc))/(pi3(Tb)-pi3(Th)).
    g_min, g_max = F(".26"), F(".54")
    c_floor, w_max = F(".54"), F(".46")
    require(low(-d_max/h_min) > g_min and high(-d_min/h_max) < g_max, "hot E3")
    require(low(-e_max/c_min) > c_floor, "cold E2")
    require(high(-d_min*(1/c_max-1/h_min)) < w_max, "E3 weight ratio")
    require(w_max*(6+g_max) < 2*(1+c_floor), "pi3(cold) / pi3(hot) < 2/3")
    p_min = g_min/(2+g_min)
    R_min = (p_min/3)/(F(1,3)-p_min)
    gain = R_min*(1-z_bound/z)
    require(gain > F(1,100), "uniform relative entropy margin")
    print(f"R > {R_min}, modal gain > {gain}, KL ratio > {1+gain} > 1.01")
    return gain


if __name__ == "__main__":
    proof()
