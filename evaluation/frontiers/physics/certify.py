"""Interval checks for fixed printed inputs, perturbations and counterexamples."""
import json
from pathlib import Path

from intervals import I, require

HERE = Path(__file__).resolve().parent
EDGES = ((0, 1), (0, 2), (1, 2))


def parse(raw):
    return [[I(x) for x in raw[key]] for key in ("E", "B")] + [
        I(raw[key]) for key in ("bath", "cold", "hot")]


def square(x):
    return x * x  # valid, possibly loose, even when x straddles zero


def gibbs(E, T):
    w = [(-e / T).exp() for e in E]
    return [x / sum(w) for x in w]


def contrast(E, T):
    p = gibbs(E, T)
    mean = sum(x * y for x, y in zip(p, E))
    return [x * (e - mean) for x, e in zip(p, E)]  # T² dp/dT


def determinant(x, y):
    return x[0] * y[1] - x[1] * y[0]


def signed_terms(x, E, B, bath):
    # det(x, -R x) on raw (x1,x2) coordinates, in edge order 12, 13, 23.
    a, b, c = x
    i, j, k = (v * (e / bath).exp() for v, e in zip(x, E))
    return [r * (-h / bath).exp() for r, h in
            zip((c * (i - j), -b * (i - k), a * (j - k)), B)]


def boundary(terms, bath):
    """Signed infinity-norm distance to the zero of one linear conductance form."""
    pos = sum(x for x in terms if x > 0)
    neg = sum(-x for x in terms if x < 0)
    require(all(x > 0 or x < 0 for x in terms) and pos > 0 and neg > 0,
            "each coefficient must have a resolved sign, with both signs present")
    return bath / 2 * (pos / neg).ln()


class Chain:
    def __init__(self, E, B, bath, cold, hot):
        require(len(E) == len(B) == 3 and E[0] < E[1] < E[2], "energy order")
        require(all(h.lo >= E[j].hi for h, (_, j) in zip(B, EDGES)), "sublevel barrier")
        require(0 < cold < hot and (0 < bath < cold or hot < bath), "temperature order")
        self.E, self.B, self.bath, self.cold, self.hot = E, B, bath, cold, hot
        self.cooling = bath < cold
        self.pi = gibbs(E, bath)
        # Positive decay operator H=-R on x3=-x1-x2.
        a, b, c = ((-h / bath).exp() for h in B)
        u, v, w = ((e / bath).exp() for e in E)
        self.h11, self.h12 = (a + b) * u + b * w, b * w - a * v
        self.h21, self.h22 = c * w - a * u, (a + c) * v + c * w
        tr = self.h11 + self.h22
        self.gap = (square(self.h11 - self.h22) + 4 * self.h12 * self.h21).sqrt()
        self.f = (tr + self.gap) / 2
        # Positive determinant avoids subtracting comparable quantities across boxes.
        self.s = (a*b + b*c + c*a) * (u*v + v*w + w*u) / self.f
        self.row3 = b*u, c*v, (a+b)*u + (a+c)*v - self.s
        require(0 < self.s < self.f, "unresolved spectral separation")
        self.F, self.N = [self.modes(T) for T in
                          ((hot, cold) if self.cooling else (cold, hot))]

    def modes(self, T):
        # z=p/pi-1 = A exp(-s tau) + B exp(-f tau) componentwise.
        d = [a - b for a, b in zip(gibbs(self.E, T), self.pi)]
        x, y, z = d
        # Compute small components directly before using conservation of mass.
        fast2 = (self.h21 * x + (self.h22 - self.s) * y) / self.gap
        slow3 = sum(a*b for a, b in zip(self.row3, d)) / self.gap
        slow2, fast3 = y - fast2, z - slow3
        return ([a / p for a, p in zip((-slow2-slow3, slow2, slow3), self.pi)],
                [a / p for a, p in zip((-fast2-fast3, fast2, fast3), self.pi)])

    def weights(self, state):
        return [sum(p * square(a) for p, a in zip(self.pi, mode)) for mode in state]

    def gap_KL(self, time, derivative=False):
        def kl(state):
            total = I(0)
            for p, a, b in zip(self.pi, *state):
                x = a * (-self.s * time).exp()
                y = b * (-self.f * time).exp()
                z = x + y
                factor = -self.s * x - self.f * y if derivative else 1 + z
                total += p * factor * (1 + z).ln()
            return total
        return kl(self.F) - kl(self.N)

    def tangent(self, T):
        # Slow left eigenvector is proportional to the second projector row.
        u, v = -self.h21, self.f - self.h22
        a, b = self.E[1] - self.E[0], self.E[2] - self.E[0]
        m = b / a
        coefs = (v - u, -m * u, -(m - 1) * v)
        require(coefs[0] > 0 and coefs[2] < 0 and sum(coefs) < 0,
                "stationary point proof needs a sign change")
        return coefs[0] + coefs[1] * ((a - b) / T).exp() + coefs[2] * (-b / T).exp()

    def locate(self, T_lo, T_hi, t_lo, t_hi):
        require(self.tangent(I(T_lo)) > 0 > self.tangent(I(T_hi)), "tangency bracket")
        signs = [self.gap_KL(I(x)) for x in (t_lo, t_hi)]
        require(signs[0] > 0 > signs[1], "entropy crossing bracket")
        return {"temperature": [T_lo, T_hi], "time": [t_lo, t_hi],
                "KL_F_minus_N_at_ends": [x.report(20) for x in signs]}

    def radii(self):
        d, e = [[p - q for p, q in zip(gibbs(self.E, T), self.pi)] for T in
                ((self.hot, self.cold) if self.cooling else (self.cold, self.hot))]
        u, v = [[x + k * y for x, y in zip(d, e)] for k in (1, -1)]
        sign = 1 if self.cooling else -1
        require(sign * determinant(u, v) > 0, "orientation")
        require(sum(a * b / p for a, b, p in zip(u, v, self.pi)) > 0, "acute angle")
        terms = [[sgn * c for c in signed_terms(x, self.E, self.B, self.bath)]
                 for sgn, x in ((sign, u), (-sign, v))]
        ru, rv = [boundary(row, self.bath) for row in terms]
        require(ru > 0 and -ru < rv < ru, "active face")
        require((rv > 0 if self.cooling else rv < 0), "printed-pair ordering")
        require(terms[1][0] * rv > 0 and terms[1][1] * rv > 0 and
                terms[1][2] * rv < 0, "extremizing perturbation (+,+,-)")
        require(self.B[2] - (rv if self.cooling else -rv) > self.E[2], "admissible boundary")
        return {"signed_radii_u_v": [ru.report(), rv.report()],
                "signed_edge_terms": [[x.report(17) for x in row] for row in terms]}


def line(state, r):
    return [x + r * y for x, y in zip(*state)]


def tie(state, i, j):
    A, B = state
    return (A[j] - A[i]) / (B[i] - B[j])


def hinge(pi, y, w):
    def positive(v):
        return I(max(v.lo, 0), max(v.hi, 0))
    return sum(p * positive(x - w) for p, x in zip(pi, y))


def check_middle(pi, X, Y, low, middle, high):
    """The min and max hinges follow from range inclusion, checked by the caller."""
    w = X[middle]
    require(X[low] < w < X[high], "wrong ordering")
    margin = hinge(pi, X, w) - hinge(pi, Y, w)
    require(margin > 0, "middle hinge")
    return margin


def cooling_order(c):
    # N dominates F for the first time (as tau increases) when F3 = N2.
    F, N = c.F, c.N
    require(F[1][2] > N[1][1], "slope for F3-N2")
    r = (N[0][1] - F[0][2]) / (F[1][2] - N[1][1])
    require(0 < r < 1, "interior ordering transition")
    for z in (r, I(1)):
        a, b = line(F, z), line(N, z)
        require(a[2] > b[0] and a[2] > b[2], "earlier maximum witness")
    margins = []
    for z in (I(0), r):
        X, Y = line(N, z), line(F, z)
        require(all(X[0] < y for y in Y) and X[1] > Y[0] and X[1] > Y[1],
                "range inclusion")
        if z is not r:  # At r, Y3 = X2 by definition.
            require(X[1] > Y[2], "limiting maximum")
        margins.append(check_middle(c.pi, X, Y, 0, 2, 1).report())
    tau = -r.ln() / c.gap
    require(tau < 17, "tail endpoint")
    return {"r": r.report(), "onset": tau.report(), "middle_margins": margins}


def heating_order(c):
    # Check F >= N at r=0,1 and every internal pairwise tie of F.
    margins = []
    for z, order in ((I(0), (2, 0, 1)), (I(1), (2, 1, 0))):
        X, Y = line(c.F, z), line(c.N, z)
        require(all(X[order[0]] < y < X[order[2]] for y in Y), "endpoint ranges")
        margins.append(check_middle(c.pi, X, Y, *order).report())
    r = tie(c.F, 0, 1)
    require(0 < r < 1 and tie(c.F, 0, 2) < 0 and tie(c.F, 1, 2) < 0, "tie count")
    X, Y = line(c.F, r), line(c.N, r)
    require(X[2] < X[0] and all(X[2] < y < X[0] for y in Y), "interior tie range")
    return {"endpoint_middle_margins": margins, "only_tie_r": r.report(),
            "tie_time": (-r.ln() / c.gap).report(),
            "tie_X_lower": X[2].report(), "tie_X_upper": X[0].report(),
            "tie_Y": [x.report() for x in Y]}


def heating_ratio(c):
    X, Y = line(c.F, I(1)), line(c.N, I(1))
    require(X[0] > X[1] > X[2] and Y[0] > Y[1] > Y[2], "heating ratio ranges")

    def g(x):
        return ((1 + x) * (1 + x).ln() - x) / square(x)

    a, b = [x / y for x, y in zip(c.weights(c.F), c.weights(c.N))]
    require(1 < a < b, "squared projection ratios")
    bound = a * g(X[0]) / g(Y[2])
    require(bound > "1.24218", "all-time KL bound")
    return {"slow_square_ratio": a.report(), "fast_square_ratio": b.report(),
            "KL_ratio_lower_bound_expression": bound.report(),
            "KL_F_minus_N_at_0.77": c.gap_KL(I(".77")).report()}


def cover(test, ranges, depth=0):
    """Prove a strict negative upper bound on a closed box, splitting if needed."""
    y = test(*ranges)
    if y < 0:
        return 1, y.hi
    require(depth < 28, f"inconclusive on {ranges}: {y}")
    i = depth % len(ranges)
    a, b = [cover(test, ranges[:i] + [x] + ranges[i+1:], depth + 1)
            for x in ranges[i].split()]
    return a[0] + b[0], max(a[1], b[1])


def record(covered):
    n, upper = covered
    return {"boxes": n, "upper_bound": I(upper).report(16)[1]}


def cooling_unique(c):
    # On [0,9] the gap decreases. On [9,17] it is negative.
    # For the rest use the strict order proved in cooling_order.
    return {"derivative_0_9": record(cover(lambda t: c.gap_KL(t, True), [I(0, 9)])),
            "gap_9_17": record(cover(c.gap_KL, [I(9, 17)]))}


def heating_rounding():
    # β-cold = 1/.25 and β-hot = 1/.775 jointly maximize the secant ratio.
    z = I("1.45")

    def bound(e, d):
        c, h = (-e / I(".25")).exp(), (-e / I(".775")).exp()
        b, g = (-d / I(".25")).exp(), (-d / I(".775")).exp()
        return h-c + g-b - z * (g-b + g*c - b*h)

    secants = cover(bound, [I(".05", ".15"), I(".5", "1.015")])
    b12, b13, b23 = I("1.5", "2.5"), I("1.005", "1.015"), I("9.5", "10.5")
    t = I("9.5", "10.5")
    a, b, c = ((-x / t).exp() for x in (b12, b13, b23))
    v, w = (I(".05", ".15") / t).exp(), (I(".5", "1.015") / t).exp()
    # Q(z)=det(x,Hx) on x=(z,1-z,-1). A positive quadratic term gives convexity.
    require(b - c * v > 0, "convexity")
    # a*v - b*w < 0 follows by ordering the exponents before division by t.
    require(b12 - I(".05", ".15") > b13 - I(".5", "1.015"), "Q(0)")
    at_z = a*(v-z*(1+v)) + b*(z-1)*(z+w) + c*z*((1-z)*v+w)
    require(at_z < 0, "Q(1.45)")
    return {"secant_bound": record(secants), "Q_at_1.45": at_z.report()}


def cooling_rounding(c):
    trial = I(".4175", ".4185")
    B12, B23 = I("1.45", "1.55"), I("1.15", "1.25")

    def low_barrier(T):
        B = [B12, I(".75", ".84"), B23]
        return sum(signed_terms(contrast(c.E, T), c.E, B, c.bath))

    def high_barrier(x, y):
        q = Chain(c.E, [B12, x, y], c.bath, c.cold, c.hot)
        return -q.gap_KL(I("9.5"))

    target = I(".418")
    edge = signed_terms(contrast(c.E, target), c.E, c.B, c.bath)
    require(edge[0] < 0 and edge[1] < 0 and edge[2] > 0, "target tangent signs")
    radius = -boundary(edge, c.bath)
    require(0 < radius < ".05", "barrier rounding radius")
    at_limit = change_B(c, radius)
    # The determinant vanishes there by construction. Verify that the
    # tangent is fast: Rayleigh quotient exceeds the middle of the rates.
    e = contrast(c.E, target)
    p, q = at_limit.h11*e[0] + at_limit.h12*e[1], at_limit.h21*e[0] + at_limit.h22*e[1]
    norm = sum(square(x)/pi for x, pi in zip(e, c.pi))
    energy = sum(x*y/pi for x, y, pi in zip(e, [p, q, -p-q], c.pi))
    require(2*energy > norm*(at_limit.f+at_limit.s), "aligned with slow axis")
    check = at_limit.tangent(target)
    require(check.lo <= 0 <= check.hi, "tangent consistency")
    return {"radius_to_0.418": radius.report(),
            "det_if_B13_le_0.84": record(cover(low_barrier, [trial])),
            "minus_gap_9.5_if_B13_ge_0.84":
                record(cover(high_barrier, [I(".84", ".85"), B23]))}


def change_B(c, d):
    B = [x + delta for x, delta in zip(c.B, [d, d, -d])]
    return Chain(c.E, B, c.bath, c.cold, c.hot)


def perturbations(c, h):
    # Narrow independent checks on both sides of each barrier boundary.
    record_sides = {}
    for name, chain, values in (("cooling", c, (".13573", ".13574")),
                                ("heating", h, ("3.52085", "3.52086"))):
        vals = {}
        for d in values:
            model = change_B(chain, I(d))
            wf, wn = [model.weights(state)[0] for state in (model.F, model.N)]
            ratio = wf / wn
            lower = d == values[0]
            require(ratio < 1 if (lower == chain.cooling) else ratio > 1, "barrier side")
            vals[d] = ratio.report()
        record_sides[name] = vals
    # Two illustrative, nonunique fits, not inferred parameters.
    fits = []
    for e, t, shift in ((".10622115394423", ".1", ".00650907747956"),
                        (".1", ".13065060365256", ".04613860282406")):
        q = Chain([I(0), I(e), c.E[2]], [b+I(shift) for b in c.B], I(t), c.cold, c.hot)
        require(I(".05") < I(e) < ".15" and I(".05") < I(t) < ".15" and
                0 < I(shift) < ".05", "rounding cell")
        require(q.weights(q.F)[0] < q.weights(q.N)[0], "hidden example slow ordering")
        fits.append({"E2": e, "bath": t, "common_B_shift": shift,
                     **q.locate(".4179999999", ".4180000001", "8.999999999", "9.000000001")})
    # One alternate preparation gives a genuine inverse effect at the unchanged bath.
    alt = Chain(h.E, h.B, h.bath, I(".1"), h.hot)
    a, b = [alt.weights(state)[0] for state in (alt.F, alt.N)]
    require(a < b, "alternate heating preparation")
    return {"sides_F_over_N_slow_weights": record_sides, "alternative_cooling_fits": fits,
            "heating_cold_0.1": {"slow_square_ratio": (a/b).report(),
                                **alt.locate(".31587", ".31588", "1.43183", "1.43184")}}


def endpoint_trap(h):
    # Only three input fields change, all strictly inside their decimal rounding bins.
    model = Chain([I(0), I(".149"), I(1)], [I("2.49"), I("1.01"), I(10)],
                  h.bath, I(".251"), h.hot)
    try:
        heating_order(model)
    except ValueError as failure:
        require(str(failure) == "interior tie range", "endpoints must both pass")
    else:
        raise ValueError("missed order violation")
    r = tie(model.F, 0, 1)
    X, Y = line(model.F, r), line(model.N, r)
    require(Y[1] > X[0] and Y[1] > X[2], "strict transient maximum reversal")

    def cost(state, t):
        z = [x * (-model.s*t).exp() for x in line(state, (-model.gap*t).exp())]
        return hinge(model.pi, z, I(".042")) + sum(
            p*square(x) for x, p in zip(z, model.pi)) / 1000

    gaps = [cost(model.F, t) - cost(model.N, t) for t in (I(0), I("1.09"), I(2))]
    require(gaps[0] > 0 > gaps[1] and gaps[2] > 0, "convex divergence control")
    return {"tie_time": (-r.ln()/model.gap).report(),
            "hinge_quadratic_gap_at_0_1.09_2": [x.report() for x in gaps]}


def certify():
    data = json.loads((HERE / "frozen/inputs.json").read_text())
    c, h = [Chain(*parse(data[key])) for key in ("cooling", "heating")]
    overlap_inf = c.f - c.h22 - c.h21 - 3 * (
        (c.f - c.h22)*c.pi[1] - c.h21*c.pi[0])
    require(overlap_inf > 0, "positive high-temperature limit")
    ratio = c.weights(c.F)[0] / c.weights(c.N)[0]
    require(0 < ratio < 1, "cooling must be ordinary")
    require(h.tangent(I(".3")) > 0 > h.tangent(I(".78")), "heating stationary branch")
    require(h.tangent(I(".31587446953268")) > 0 > h.tangent(I(".31587446953269")),
            "heating turning point")
    return {
        "cooling": {
            **c.locate(".4009515789584141", ".4009515789584142",
                       "8.43172423063426", "8.43172423063427"),
            "slow_square_ratio": ratio.report(),
            "thermomajorization": cooling_order(c), "uniqueness": cooling_unique(c),
            "barriers": c.radii(), "rounding": cooling_rounding(c)},
        "heating": {
            "temperature": [".31587446953268", ".31587446953269"],
            "thermomajorization": heating_order(h), **heating_ratio(h),
            "barriers": h.radii(), "rounding": heating_rounding()},
        "controls": {**perturbations(c, h), "endpoint_trap": endpoint_trap(h)}}


if __name__ == "__main__":
    print(json.dumps(certify(), indent=2))
