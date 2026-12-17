"""Exact endpoint inequalities for every size and a full five-level example."""
from fractions import Fraction as Q
from itertools import combinations

R, S, lo, hi = map(Q, ("0.999995", "0.988", "0.649", "0.650"))
r, s = R**20, S**20
a, b, E, F = map(Q, ("0.3767", "0.00161", "1.0013", "1.006"))


def need(test, detail):
    if not test:
        raise ValueError(detail)


def edges(u):
    v = (a*s+b*u-1)/r
    rate = 1+r+s+u-(r*(E-1)*(-b-v)+s*(F-1)*(a-b))/b
    d12 = ((rate-E*u)*v-3*s*(a+v)-E*u*b)/(v-1)
    d13 = (-a*rate+3*r*(a+v)+F*u*(a-b))/(-a-1)
    return v, rate, d12, d13


def uniform():
    cap = Q("0.0004")
    need(2*hi**20 < cap and Q("0.9999") < r < 1 and Q(".785") < s < Q(".786"), "weights")
    low, high = Q("-.704178"), Q("-.704176")
    for u in (0, cap):
        v, rate, x, y = edges(u)
        need(low < v < high and rate > 0, "mode")
        need(Q(".010") < x < Q(".011") and Q("1.020") < y < Q("1.021"), "positive edges")
    need(edges(cap)[1]-edges(0)[1] == E*cap, "affine slope")
    # For 123 and 12k use the high branch. Discard the positive q_k term.
    for B, D, bound in [(Q("1.021"), Q(3), Q(".5")), (Q(1), E, Q(".00119"))]:
        need(2*Q(".011") < 1+r*D, "high switch")
        need((1-r)*(Q(".010")-B)+r*(D-B) > bound*max(Q(".011"), B, r*D), "high")
    for z, left, right, B, bound in [(s, Q("1.020"), Q("1.021"), Q(1), Q(".004")),
                                    (s/r, Q(3), Q(3), E, Q(".00122"))]:
        need(B+z*F < (1+z)*left, "low switch")
        need(z*(F-B) > bound*max(right, B, z*F), "low")
    need(2*max(E, F) < 2**4, "tail rate comparison")

    def amplitude(i, v, t):
        return (-1-R**i*v+S**i*a+b*t)/(1+R**i+S**i+t)
    for i in (2, 3):
        need(amplitude(i, high, 0) > b, "decreasing amplitude magnitude")
    upper, lower = Q(".01918031"), Q(".01945279")
    need(amplitude(2, low, 2*lo**2) < upper, "hot")
    need(amplitude(3, high, 2*hi**3) > lower, "cold")
    need(1-upper/lower > Q(".014"), "gain")
    print("Uniform rational bounds passed.")


def five():
    roots = [Q(1), R, S, hi, lo]
    q = [x**20 for x in roots]
    v, rate, x, y = edges(q[3]+q[4])
    f = [Q(1), v, -a, -b, -b]
    indices = range(len(q))
    d = [[0, x, y, 1, 1], [x, 0, 3, E, E], [y, 3, 0, F, F],
         [1, E, F, 0, 16/q[3]], [1, E, F, 16/q[3], 0]]
    need(sum(z*w for z, w in zip(q, f)) == 0, "not centered")
    for i, j in combinations(indices, 2):
        need(q[i] > q[j] > 0 and d[i][j] == d[j][i] > 0, "weights and conductances")
    for i in indices:
        need(sum(q[j]*d[i][j]*(f[i]-f[j]) for j in indices) == rate*f[i], "eigenvector")
        if i:
            need(sum(q[j]*(f[j]-f[i]) for j in range(i)) > 0, "contrast")
    margins = []
    for i, j, k in combinations(indices, 3):
        A, B, D = q[i]*d[i][j], q[i]*d[i][k], q[j]*d[j][k]
        z = q[j]/q[i]
        K = (B+D)/(A*(1+z))
        high = A*(1-z)-B*(1+q[k]/(2*q[i]))+D*(1+q[k]/(2*q[j]))
        low = D-B*z
        residual = min(high, low) if K == 1 else (high if K > 1 else low)
        margins.append(residual/max(A, B, D))

    def value(i):
        return sum(z*t**i for z, t in zip(f, roots))/sum(t**i for t in roots)
    gain = 1-abs(value(2)/value(3))
    need(len(margins) == 10 and min(margins) > Q(".00119"), "triplet margin")
    need(Q(".01466") < gain < Q(".01467"), "five-level reversal")
    print(f"Five levels, m = {float(min(margins)):.10f}, G = {float(gain):.10f} (rounded).")


if __name__ == "__main__":
    uniform()
    five()
