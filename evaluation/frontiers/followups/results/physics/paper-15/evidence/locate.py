"""Locate a trial mean and a covariance. Approximate search only."""
from decimal import Decimal as D, getcontext
from pathlib import Path
import json

getcontext().prec = 55
data = json.loads(Path("support/observations.json").read_text(),
                  parse_float=D, parse_int=D)
x, deviations = zip(*data["archive"]["obs"])
S = [[(a*a if i == k else D(0)) for k in range(len(x))]
     for i, a in enumerate(deviations)]
for i, k, rho in data["archive"]["links"]:
    i, k = int(i)-1, int(k)-1
    S[i][k] = S[k][i] = rho*deviations[i]*deviations[k]
j = int(data["apparatus_id"])-1
X, s = x[j], deviations[j]
y = data["current_estimates"]
u = [z*rel/D(10000000) for z, rel in
     zip(y, data["relative_uncertainty_tenths_ppm"])]
T = [[rho*a*b/100 for rho, b in zip(row, u)]
     for row, a in zip(data["correlation_hundredths"], u)]


def summary(z, cov):
    """Reduce the data and the constant vector to uncorrelated contrasts."""
    a = [row[:] + [zi, D(1)] for row, zi in zip(cov, z)]
    for i, row in enumerate(a):
        for below in a[i+1:]:
            k = below[i] / row[i]
            for l in range(i, len(row)):
                below[l] -= k*row[l]
    precision = sum(row[-1]**2/row[i] for i, row in enumerate(a))
    mean = sum(row[-1]*row[-2]/row[i] for i, row in enumerate(a)) / precision
    q = sum((row[-2]-row[-1]*mean)**2/row[i] for i, row in enumerate(a))
    return precision, mean, q


def zero(f, lo, hi):
    """Approximate a root with endpoint signs - and +."""
    assert f(lo) < 0 < f(hi)
    for _ in range(135):
        mid = (lo+hi)/2
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


A, m, q = summary(x, S)
B, n, k = summary(y, T)
print("Archive precision, mean, Q:", A, m, q)
print("Current precision, mean, Q:", B, n, k)
t = zero(lambda u: 100 * u**15 * (17-15*u)**2 - 1, D(0), D(1))
goal = q*(1/t-1)
print("Critical D and F:", goal, 15*goal/(4*q))


def h(v):
    return (k+B*(v-n)**2).sqrt()


def upper(v, R):
    return A*(v-m)**2 + (h(v)+R*abs(X-v)/s)**2/(1-R**2)


def trial(R):
    def slope(v):
        H = h(v)
        return A*(v-m) + (H+R*(X-v)/s)*(B*(v-n)/H-R/s)/(1-R**2)
    return zero(slope, n, X)


R = zero(lambda r: upper(trial(r), r)-goal, D(0), D('0.8'))
v = trial(R)
b = [s*R*(v-z)/h(v) for z in y]
print("Radius:", R)
print("Mean, h, c:", v, h(v), (X-v)/s)
print("Covariances and pair correlations:")
for a, ui in zip(b, u):
    print(a, a/(s*ui))
print("s h'(X):", s*B*(X-n)/h(X))
# Round the radius a little upward to allow for componentwise rounding.
R_trial = D('0.507214001665')
print("Suggested trial mean:", v.quantize(D("0.000001")))
print("Suggested vector rounded after scaling to", R_trial)
for bi in b:
    print((bi*R_trial/R).quantize(D('0.000000001')))
