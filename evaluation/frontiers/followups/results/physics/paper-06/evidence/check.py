"""Exact checks of a global exclusion and a direct 20-dimensional witness."""
import json
from fractions import Fraction as Q
from math import isqrt
from pathlib import Path

L = Q("0.50721400166")
U = Q("0.50721400167")
v = Q("6674266.242594")
witness = list(map(Q, ["7431.879185172", "2919.719589168",
                       "19396.840646873", "7503.311790914"]))
coarse = list(map(Q, [7432, 2920, 19397, 7503]))
cut = Q(1, 20)


def require(test, message):
    if not test:
        raise ValueError(message)


def inverse(V):
    """Gauss-Jordan. Positive pivots certify SPD for symmetric V."""
    n = len(V)
    require(all(len(row) == n for row in V), "square")
    require(all(V[i][k] == V[k][i] for i in range(n) for k in range(n)),
            "symmetric")
    M = [[Q(x) for x in row] + [Q(i == k) for k in range(n)]
         for i, row in enumerate(V)]
    for i in range(n):
        p = M[i][i]
        require(p > 0, "positive pivot")
        M[i] = [x/p for x in M[i]]
        for k in range(n):
            if i != k and M[k][i]:
                f = M[k][i]
                M[k] = [x-f*y for x, y in zip(M[k], M[i])]
    return [row[n:] for row in M]


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def quadratic(x, W):
    return dot(x, [dot(row, x) for row in W])


def fit(z, W):
    weights = list(map(sum, W))
    precision = sum(weights)
    mean = dot(z, weights)/precision
    q = quadratic([zi-mean for zi in z], W)
    return precision, mean, q


def sqrt_floor(z, places=18):
    """Integer floor of 10**places times sqrt(z)."""
    require(z >= 0, "nonnegative radicand")
    i = isqrt((z.numerator * 10**(2*places)) // z.denominator)
    require(i*i <= z*10**(2*places) < (i+1)**2, "root bounds")
    return i


def show(name, value, root=False, places=18):
    """Print a lower endpoint. Add a unit in the last place for an upper one."""
    scale = 10**places
    i = sqrt_floor(value, places) if root else (value*scale)//1
    print(f"{name:25s} {i//scale}.{i%scale:0{places}d}")


d = json.loads(Path("support/observations.json").read_text(), parse_float=Q)
x, sig = [list(col) for col in zip(*d["archive"]["obs"])]
j = d["apparatus_id"]-1
X, s = x[j], sig[j]
S = [[Q(si**2 if i == k else 0) for k in range(len(x))]
     for i, si in enumerate(sig)]
for i, k, rho in d["archive"]["links"]:
    S[i-1][k-1] = S[k-1][i-1] = rho*sig[i-1]*sig[k-1]
y = d["current_estimates"]
u = [Q(yi*ri, 10**7) for yi, ri in
     zip(y, d["relative_uncertainty_tenths_ppm"])]
T = [[Q(d["correlation_hundredths"][i][k], 100)*u[i]*u[k]
      for k in range(len(y))] for i in range(len(y))]
require((len(x), len(y), j, s) == (16, 4, 1, 160), "input sizes and apparatus")
require(all(S[j][i] == 0 for i in range(len(x)) if i != j), "isolated j")
W = inverse(T)
A, m, q = fit(x, inverse(S))
B, n, k = fit(y, W)
require(q > 0 and k > 0 and n < m < X, "positive residuals and mean order")
require((s*B*(X-n))**2 > k+B*(X-n)**2, "s h'(X) > 1")
print("All displayed numbers are rounded DOWN. Add 1 last place for upper bounds.")
for name, value in [("A", A), ("m", m), ("q", q), ("B", B), ("n", n), ("k", k)]:
    show(name, value)
show("s h'(X)", (s*B*(X-n))**2/(k+B*(X-n)**2), root=True)


def p2(D):
    """Square of the upper F tail as a function of the added sum of squares."""
    require(D >= 0, "nonnegative D")
    t = q/(q+D)
    return t**15 * (17-15*t)**2 / 4


def describe(title, D):
    print(title)
    show("D", D)
    show("F", 15*D/(4*q))
    show("tail", p2(D), root=True)


def joint(b, title):
    """Direct GLS check on the 20 by 20 covariance, including PD."""
    C = [b if i == j else [0]*len(y) for i in range(len(x))]
    V = [row+cross for row, cross in zip(S, C)]
    V += [list(cross)+row for row, cross in zip(T, zip(*C))]
    _, mu, q20 = fit(x+y, inverse(V))
    D = q20-q
    # Cross-check using the conditional 4 by 4 covariance and stationarity.
    w = [Q(bi)/s for bi in b]
    Wc = inverse([[entry-wi*wk for entry, wk in zip(row, w)]
                  for row, wi in zip(T, w)])

    def conditional(a):
        residual = [yi-a-wi*(X-a)/s for yi, wi in zip(y, w)]
        return A*(a-m)**2 + quadratic(residual, Wc)

    require(conditional(mu) == D and conditional(mu-1) == conditional(mu+1) > D,
            "conditional form and fitted mean")
    r2 = quadratic(b, W)/s**2
    require(0 <= r2 < 1, "permissible radius")
    describe(title, D)
    show("radius", r2, root=True)
    show("joint mean", mu)
    show("Q20", q20)
    return r2, D


# Cross-check the zero case with the identity for combining two fits.
_, D0 = joint([0]*4, "Uncorrelated control")
require(D0 == k+A*B*(m-n)**2/(A+B), "two fits at zero")
require(Q("0.48")**2 < p2(D0) < Q("0.49")**2, "control tail")
require(0 < L < U < 1 and U-L == Q(1, 10**11), "gap")

# One common trial mean for every covariance in the entire closed L ball.
h2 = quadratic([yi-v for yi in y], W)
require(h2 == k+B*(v-n)**2, "two ways to compute h squared")
h_up = Q(sqrt_floor(h2, 24)+1, 10**24)
require(h_up**2 > h2, "upper bound on h")
c = abs(X-v)/s
D_upper = A*(v-m)**2+(h_up+L*c)**2/(1-L**2)
describe("Universal bound at L (tail is a LOWER bound)", D_upper)
show("h_up", h_up, places=24)
show("abs(c)", c)
require(p2(D_upper) > Q("0.05000000000069785")**2 > cut**2 and
        D_upper < Q("159.442611645277665"), "all radii <= L miss the cut")

r2, D1 = joint(witness, "Explicit witness")
require(L**2 < r2 < U**2 and p2(D1) < cut**2, "primary witness")
require(Q("0.507214001664989040")**2 <= r2 < Q("0.507214001664989041")**2,
        "reported witness radius")
require(Q("159.442611647519465") < D1 < Q("159.442611647519466"),
        "reported witness increment")
require(Q("3.055568275935063") < 15*D1/(4*q) < Q("3.055568275935064"),
        "reported witness F")
require(Q("0.04999999999862924")**2 < p2(D1) < Q("0.04999999999862925")**2,
        "reported witness tail")
for i in range(4):
    show("pair correlation "+str(i+1), witness[i]/(s*u[i]))
r2_neg, D_neg = joint([-bi for bi in witness], "Opposite direction control")
require(r2_neg == r2 and p2(D_neg) > cut**2, "direction matters")

r2_coarse, D_coarse = joint(coarse, "Integer candidate")
require(r2_coarse < Q("0.507219")**2 and p2(D_coarse) < Q("0.049999")**2,
        "integer witness")
# Direct comparisons bracket the critical values without a quantile library.
d_low, d_high = Q("159.44261164603394"), Q("159.44261164603395")
f_low, f_high = Q("3.05556827590659"), Q("3.05556827590660")
require(p2(d_low) > cut**2 > p2(d_high), "critical D bracket")
require(p2(4*q*f_low/15) > cut**2 > p2(4*q*f_high/15), "critical F bracket")
print("Critical D in", "[159.44261164603394, 159.44261164603395]")
print("Critical F in", "[3.05556827590659, 3.05556827590660]")
print("Verified the global bound and primary witness.")
