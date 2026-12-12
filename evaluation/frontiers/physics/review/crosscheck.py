"""Independent numerical review of Lu & Raz, PNAS 114, 5083 (2017).

Run: python3 -B -S crosscheck.py. Reads no files. Uses only standard Python.
This is a high-precision cross-check, not an interval or formal proof. Inputs in
the first two cases come directly from PNAS Eqs. 2–5 and the Fig. 2/4 examples.
Times are in units of inverse attempt frequency. Signed gaps are far minus near.
"""
from decimal import Decimal as D, localcontext
from itertools import combinations, product
import json


def check(test, why):
    if not test:
        raise ArithmeticError(why)


def vector(values):
    return tuple(D(x) for x in values)


# Order is E1, E2, E3, B12, B13, B23, bath, far, near.
COOL = vector(("0", ".1", ".7", "1.5", ".8", "1.2", ".1", "1.3", ".42"))
HEAT = vector(("0", ".1", "1", "2", "1.01", "10", "10", ".3", ".78"))
N = range(3)
EDGES = tuple(combinations(N, 2))
ZERO, ONE = D(0), D(1)
TOL = D("1e-43")


def dot(u, v):
    return sum(x * y for x, y in zip(u, v))


def apply(row, matrix):
    return tuple(dot(row, col) for col in zip(*matrix))


def combine(a, u, b, v):
    return tuple(a * x + b * y for x, y in zip(u, v))


def normalized(x):
    norm = dot(x, x).sqrt()
    return tuple(a / norm for a in x)


def root(fun, low, high):
    low, high = D(low), D(high)
    fl, fh = fun(low), fun(high)
    check(fl * fh < 0, "no sign change")
    for _ in range(102):
        mid = (low + high) / 2
        val = fun(mid)
        if not val:
            return mid
        if val * fl > 0:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def matrix_exponential(Q, t):
    """Taylor series of the full row generator after scaling, then squaring."""
    steps = 0
    while t * max(sum(map(abs, row)) for row in Q) > D(".5"):
        t /= 2
        steps += 1
    term = total = tuple(tuple(D(int(i == j)) for j in N) for i in N)
    for k in range(1, 101):
        term = tuple(tuple(t * x / k for x in apply(row, Q)) for row in term)
        total = tuple(combine(1, a, 1, b) for a, b in zip(total, term))
        if max(abs(x) for row in term for x in row) < D("1e-56"):
            break
    else:
        raise ArithmeticError("matrix exponential series did not converge")
    for _ in range(steps):
        total = tuple(apply(row, total) for row in total)
    return total


class Model:
    def __init__(self, values):
        self.values = values
        self.E, self.B = values[:3], values[3:6]
        self.T, self.far, self.near = values[6:]
        self.pi = self.gibbs(self.T)
        self.sqrtpi = tuple(x.sqrt() for x in self.pi)
        # The matrix acts on the right of row probabilities. Each jump
        # rate uses the departure energy. Build the diagonal by conservation.
        Q = [[ZERO for _ in N] for _ in N]
        for (i, j), barrier in zip(EDGES, self.B):
            Q[i][j] = ((self.E[i] - barrier) / self.T).exp()
            Q[j][i] = ((self.E[j] - barrier) / self.T).exp()
        for i in N:
            Q[i][i] = -sum(Q[i])
        self.Q = Q
        check(max(map(abs, apply(self.pi, Q))) < TOL, "stationarity")
        # Conjugate the decay operator to a real symmetric matrix. Diagonalize
        # by a rotation in an orthonormal frame normal to sqrt(pi).
        w = self.sqrtpi
        H = tuple(tuple(-Q[i][j] * w[i] / w[j] for j in N) for i in N)
        check(max(abs(H[i][j] - H[j][i]) for i, j in EDGES) < TOL, "balance")
        x = normalized((w[1], -w[0], ZERO))
        y = normalized((w[0]*w[2], w[1]*w[2], -w[0]*w[0]-w[1]*w[1]))
        a, b, c = dot(x, apply(x, H)), dot(y, apply(x, H)), dot(y, apply(y, H))
        # The smaller eigenvalue of the restriction is used only to find
        # a vector. The rates below are full Rayleigh quotients.
        low = (a + c - ((a-c)**2 + 4*b*b).sqrt()) / 2
        u, v = normalized((b, low-a) if a >= c else (c-low, -b))
        slow = combine(u, x, v, y)
        if slow[1] < 0:
            slow = tuple(-z for z in slow)
        fast = combine(-v, x, u, y)
        self.rates = tuple(dot(z, apply(z, H)) for z in (slow, fast))
        check(0 < self.rates[0] < self.rates[1], "decay spectrum")
        self.axes = tuple(tuple(a / b for a, b in zip(z, w)) for z in (slow, fast))
        for axis, rate in zip((slow, fast), self.rates):
            residual = combine(1, apply(axis, H), -rate, axis)
            check(max(map(abs, residual)) < TOL, "eigenvector residual")
        self.amps = tuple(self.projection(t) for t in (self.far, self.near))

    def gibbs(self, t):
        q = tuple((-e/t).exp() for e in self.E)
        return tuple(x/sum(q) for x in q)

    def projection(self, t):
        return tuple(dot(axis, self.gibbs(t)) for axis in self.axes)

    def slope(self, t):
        p = self.gibbs(t)
        avg = dot(p, self.E)
        return dot(self.axes[0], (a*(b-avg) for a, b in zip(p, self.E))) / (t*t)

    def weights(self):
        return tuple((u/v)**2 for u, v in zip(*self.amps))

    def lines(self):
        return tuple(tuple((a*x, b*y) for x, y in zip(*self.axes)) for a, b in self.amps)

    def gap(self, time, cost=None):
        s, f = self.rates
        u, v = (-s*time).exp(), (-f*time).exp()
        if cost is None:
            cost = lambda x: x*x.ln() - x + 1
        def distance(ab):
            z = combine(ab[0]*u, self.axes[0], ab[1]*v, self.axes[1])
            return dot(self.pi, (cost(1+x) for x in z))
        return distance(self.amps[0]) - distance(self.amps[1])

    def direct(self, time):
        """Eq. 5, matrix exponential and two independently propagated states."""
        dynamics = matrix_exponential(self.Q, time)
        def entropy(t):
            p = apply(self.gibbs(t), dynamics)
            check(abs(sum(p)-1) < TOL and min(p) > 0, "probability")
            return sum(e*(x-y)/self.T + x*x.ln() - y*y.ln()
                       for x, y, e in zip(p, self.pi, self.E))
        gap = entropy(self.far) - entropy(self.near)
        check(abs(gap-self.gap(time)) < TOL, "Eq. 5 vs spectral KL")
        return gap

    def crossing(self):
        high = ONE
        for _ in range(10):
            if self.gap(high) < 0:
                break
            high *= 2
        t = root(self.gap, 0, high)
        eps = D("1e-19")
        check(self.direct(t-eps) > 0 > self.direct(t+eps), "crossing against Eq. 5")
        return t

    def shifted(self, d, signs=(1, 1, -1)):
        new = tuple(b+d*sign for b, sign in zip(self.B, signs))
        return Model(self.E + new + self.values[6:])


def lorenz_cells(model, direction=1):
    """Solve dominance for both sorted paths at every Lorenz breakpoint.

    Split at order changes of either path, then intersect affine inequalities
    on each cell. This uses cumulative sums, not positive-part hinge tests.
    """
    pi = model.pi
    X, Y = model.lines()[::direction]
    cuts = {ZERO, ONE}
    for path in (X, Y):
        for (a, b), (c, d) in combinations(path, 2):
            if b != d:
                crossing = (c-a)/(b-d)
                if 0 < crossing < 1:
                    cuts.add(crossing)
    intervals = []
    for lo, hi in zip(sorted(cuts), sorted(cuts)[1:]):
        mid = (lo+hi)/2
        def order(path):
            return sorted(N, key=lambda i: -(path[i][0]+mid*path[i][1]))
        first, second = order(X), order(Y)
        knots = {pi[o[0]] for o in (first, second)} | {1-pi[o[-1]] for o in (first, second)}
        def integral(path, permutation, mass):
            a = b = ZERO
            for i in permutation:
                w = min(mass, pi[i])
                a += path[i][0]*w
                b += path[i][1]*w
                mass -= w
            return a, b
        for w in knots:
            a, b = integral(X, first, w)
            c, d = integral(Y, second, w)
            intercept, slope = a-c, b-d
            if slope > TOL:
                lo = max(lo, -intercept/slope)
            elif slope < -TOL:
                hi = min(hi, -intercept/slope)
            elif intercept < -TOL:
                hi = -1
        if lo <= hi + TOL:
            if intervals and abs(intervals[-1][1]-lo) < TOL:
                intervals[-1][1] = hi
            else:
                intervals.append([lo, hi])
    return intervals


def threshold(model):
    """Locate the equality from modal weights without assuming its radius."""
    def weight_diff(d):
        (a, _), (b, _) = model.shifted(d).amps
        return a*a-b*b
    def signed(d, sign):
        (a, _), (b, _) = model.shifted(d).amps
        return a+sign*b
    end = model.B[2]-model.E[2]
    radius = root(lambda d: signed(d, -1), ZERO, end)
    left, right = radius-D("1e-9"), radius+D("1e-9")
    check(weight_diff(left)*weight_diff(right) < 0, "barrier crossing")
    # Check all eight corners of the *larger*, unconstrained box just inside.
    nominal = weight_diff(ZERO)
    for signs in product((1,-1), repeat=3):
        (x,_), (y,_) = model.shifted(left, signs).amps
        check((x*x-y*y)*nominal > 0, "earlier corner crossing")
    limit = model.shifted(radius)
    (a, b), (c, d) = limit.amps
    check(abs(a-c) < D("1e-24"), "slow vectors disagree at boundary")
    # At equality the common slow part cancels. The first nonzero term
    # in D_F-D_N is quadratic if f<2s, cubic if f>2s.
    s, f = limit.rates
    A, B = limit.axes
    mixed = dot(limit.pi, (x*x*y for x,y in zip(A,B)))
    coeff = (b*b-d*d)/2 if f < 2*s else -(b-d)*a*a*mixed/2
    check(f != 2*s and coeff > 0, "sign at equality")
    result = dict(radius=radius, fast_over_slow=f/s, leading_KL_coefficient=coeff)
    if signed(ZERO, 1)*signed(end, 1) < 0:
        second = root(lambda d: signed(d, 1), ZERO, end)
        check(radius < second < end and weight_diff(second+D("1e-9")) > 0,
              "second barrier crossing")
        result["second_radius_along_direction"] = second
    return result


def secant_check():
    """Independently maximize the heating Gibbs secant by monotonicity."""
    a, b = ONE/D(".775"), D(4)
    e = D(".15")
    h, c = (-a*e).exp(), (-b*e).exp()
    check(b*c > a*h, "secant numerator monotonicity")
    # For fixed e, the derivative's sign is the sign of an increasing
    # function of E3. A maximum must therefore lie at an endpoint.
    def z(d):
        g, B = (-a*d).exp(), (-b*d).exp()
        return (h-c+g-B)/(g-B+g*c-B*h)
    ends = tuple(z(d) for d in vector((".5", "1.015")))
    # At zmax, bound the determinant using independently relaxed extrema.
    Z = max(ends)
    vmin, wmax = (D(".05")/D("10.5")).exp(), (D("1.015")/D("9.5")).exp()
    x = (-D("2.5")/D("9.5")).exp()
    y = (-D("1.005")/D("10.5")).exp()
    zrate = (-D("9.5")/D("10.5")).exp()
    check(1 < Z < 2 and wmax + (1-Z)*vmin > 0, "endpoint signs")
    upper = x*((1-Z)*vmin-Z) + y*(Z-1)*(Z+wmax) + zrate*Z*(wmax+(1-Z)*vmin)
    check(upper < 0, "rounded heating boundary")
    return dict(secant_endpoints=ends, determinant_upper_estimate=upper)


def stress_heating():
    """Exercise all vertices of the capped box as controls, not a proof."""
    # The polygon for (E3,B13) has a sloping top edge E3=B13.
    polygon = [vector(pair) for pair in ((".5","1.005"),(".5","1.015"),
                                       ("1.005","1.005"),("1.015","1.015"))]
    edges = [vector(pair) for pair in ((".05",".15"),("1.5","2.5"),
                                     ("9.5","10.5"),("9.5","10.5"),
                                     (".25",".35"),(".775",".785"))]
    gains, ratios = [], []
    for (d, b13), (e, b12, b23, bath, cold, hot) in product(polygon, product(*edges)):
        m = Model((ZERO, e, d, b12, b13, b23, bath, cold, hot))
        (a, b), (c, h) = m.amps
        gains.append(min(a/c, b/h)-1)
        # Check the two eigenvectors after orienting them along the
        # preparation. A failure here would invalidate the cone argument.
        u, v = [tuple(x * (1 if scale > 0 else -1) for x in axis)
                for axis, scale in zip(m.axes, (c, h))]
        check(u[2] < u[0] < 0 < u[1] and v[2] < v[1] < 0 < v[0],
              "unexpected eigenvector signs")
        for t in vector((0, ".2", ".77", "1.09", "2", "6")):
            s, f = m.rates
            z = combine(c*(-s*t).exp(), m.axes[0], h*(-f*t).exp(), m.axes[1])
            near = dot(m.pi, ((1+x)*(1+x).ln()-x for x in z))
            ratios.append(1+m.gap(t)/near)
    check(len(gains) == 256 and min(gains) > D(".01") and min(ratios) > D("1.01"),
          "physical vertex stress test")
    return dict(vertices=len(gains), min_modal_gain=min(gains), min_sampled_ratio=min(ratios))


def summarize():
    c, h = Model(COOL), Model(HEAT)
    out = {}
    for name, model in (("cooling",c), ("heating",h)):
        peak = root(model.slope, ".05", 2)
        check(model.slope(peak-D("1e-12")) > 0 > model.slope(peak+D("1e-12")), "turning point")
        out[name] = dict(rates=model.rates, signed_slow=[ab[0] for ab in model.amps],
                         squared_ratios=model.weights(), peak_T=peak, boundary=threshold(model))
    cooling_order = lorenz_cells(c, -1)
    heating_order = lorenz_cells(h)
    check(len(cooling_order) == 1 and cooling_order[0][0] == 0, "cooling dominance")
    check(heating_order == [[0,1]], "heating dominance")
    onset = -cooling_order[0][1].ln()/(c.rates[1]-c.rates[0])
    crossing = c.crossing()
    check(crossing < onset and c.weights()[0] < 1 < h.weights()[0], "nominal order")
    out["cooling"].update(KL_time=crossing, lorenz_time=onset, gap_at_9=c.direct(D(9)),
                          gap_at_10=c.direct(D(10)), slope_at_published_T=c.slope(D(".418")),
                          slope_at_cold_T=c.slope(c.near))
    out["heating"].update(lorenz_r=heating_order, gap_at_077=h.direct(D(".77")),
                          rounding=secant_check())
    # The bounds are conditional on the barrier cap. This variant lies in
    # the independent decimal bins but violates E3 <= B13 deliberately.
    no_cap = Model(vector((0,".149","1.49",2,"1.01",10,10,".251",".776")))
    check(no_cap.weights()[0] < 1, "negative control without the cap")
    # The three altered inputs and hinge below reproduce the challenge
    # specified in section 4. They supply no target outputs.
    trap = Model(vector((0,".149",1,"2.49","1.01",10,10,".251",".78")))
    trap_order = lorenz_cells(trap)
    check(len(trap_order) == 2 and trap_order[0][0] == 0 and trap_order[-1][1] == 1,
          "interior loss of dominance")
    def hinge(x):
        return max(x-D("1.042"), ZERO) + (x-1)**2/1000
    gaps = [trap.gap(t, hinge) for t in vector((0,"1.09",2))]
    check(gaps[0] > 0 > gaps[1] and gaps[2] > 0, "transient crossing")
    alt = Model(HEAT[:7] + (D(".1"), HEAT[-1]))
    out["controls"] = dict(physical_vertices=stress_heating(),
                           unguarded_slow_ratio=no_cap.weights()[0],
                           unguarded_KL_time=no_cap.crossing(), trap_lorenz_r=trap_order,
                           hinge_gaps=gaps, trap_KL_gap=trap.direct(D("1.09")),
                           altered_cold_KL_time=alt.crossing())
    tilt = root(lambda d: c.shifted(d).slope(D(".418")), 0, ".05")
    out["cooling"].update(shift_for_0418=tilt, shifted_KL_time=c.shifted(tilt).crossing())
    # Check the shorter examples as printed in section 5, with no use of
    # the longer variants in the certificate.
    out["cooling"]["additional_inputs"] = []
    for e, bath, offset in (vector((".10622115394", ".1", ".00650907748")),
                            vector((".1", ".13065060365", ".04613860282"))):
        fit = Model((ZERO, e, c.E[-1]) + c.B + (bath, c.far, c.near))
        fit = fit.shifted(offset, (1,1,1))
        out["cooling"]["additional_inputs"].append(
            dict(E2=e, bath=bath, peak=root(fit.slope, ".1", "1.5"), crossing=fit.crossing()))
    return out


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 68
        print(json.dumps(summarize(), indent=2, default=lambda x: format(x, ".21g")))
