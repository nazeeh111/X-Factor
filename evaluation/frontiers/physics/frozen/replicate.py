"""Three-state replication. Run with python3 -B replicate.py, no third-party packages."""
import json
from decimal import Decimal as D, localcontext
from pathlib import Path

I = range(3)
PAIRS = ((0, 1), (0, 2), (1, 2))


def need(ok, why):
    if not ok:
        raise ValueError(why)


def apply(matrix, p):
    return [sum(x * y for x, y in zip(row, p)) for row in matrix]


def gibbs(E, T):
    w = [(-e / T).exp() for e in E]
    return [x / sum(w) for x in w]


def generator(E, B, bath):
    R = [[D(0)] * 3 for _ in I]
    for (i, j), barrier in zip(PAIRS, B):
        for a, b in ((i, j), (j, i)):
            R[a][b] = ((E[b] - barrier) / bath).exp()
            R[b][b] -= R[a][b]
    return R


def spectrum(R):
    trace = -sum(R[i][i] for i in I)
    minors = sum(R[i][i] * R[j][j] - R[i][j] * R[j][i] for i, j in PAIRS)
    gap = (trace * trace - 4 * minors).sqrt()
    need(trace > gap > 0, "two distinct decay rates required")
    return (trace - gap) / 2, (trace + gap) / 2


def root(f, lo, hi):
    left = f(lo)
    need(left * f(hi) < 0, "missing sign change")
    while hi - lo > D("1e-27"):
        mid = (lo + hi) / 2
        z = f(mid)
        if z == 0:
            return mid
        if z * left > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def uniformize(E, B, bath, p, tau):
    # Derive rates independently as symmetric edge conductance / Gibbs weight.
    rates = [[D(0)] * 3 for _ in I]
    for (a, b), h in zip(PAIRS, B):
        conductance = (-h / bath).exp()
        rates[a][b] = conductance / (-E[a] / bath).exp()
        rates[b][a] = conductance / (-E[b] / bath).exp()
    q = max(map(sum, rates))
    transition = [[(1 - sum(row) / q if i == j else row[j] / q)
                   for j in I] for i, row in enumerate(rates)]
    weight = (-q * tau).exp()
    acc = [D(0)] * 3
    for n in range(500):
        acc = [a + weight * x for a, x in zip(acc, p)]
        weight *= q * tau / (n + 1)
        if q * tau < (n + 2) / D(2) and 2 * weight < D("1e-56"):
            return acc
        p = [sum(p[i] * transition[i][j] for i in I) for j in I]
    raise ValueError("Poisson truncation bound failed")


def study(case):
    E, B = (list(map(D, case[k])) for k in ("E", "B"))
    bath, cold, hot = (D(case[k]) for k in ("bath", "cold", "hot"))
    cooling = bath < cold < hot
    need(cooling or cold < hot < bath, "temperatures out of order")
    pi = gibbs(E, bath)
    R = generator(E, B, bath)
    need(max(map(abs, apply(R, pi))) < D("1e-60"), "Gibbs stationarity")
    for i, j in PAIRS:
        need(abs(R[i][j] * pi[j] - R[j][i] * pi[i]) < D("1e-60"), "balance")
    s, f = spectrum(R)

    def project(d):
        # On the zero-sum plane the projector is (R+fI)/(f-s).
        return [(y + f * x) / (f - s) for x, y in zip(d, apply(R, d))]

    def dot(x, y):
        return sum(x[i] * y[i] / pi[i] for i in I)

    def offset(T):
        return [a - b for a, b in zip(gibbs(E, T), pi)]

    axis = project(offset(cold))
    norm = dot(axis, axis).sqrt()
    axis = [x / norm for x in axis]

    def coeff(T):
        return dot(offset(T), axis)

    def slope(T):
        p = gibbs(E, T)
        mean = sum(p[i] * E[i] for i in I)
        return dot([p[i] * (E[i] - mean) / (T * T) for i in I], axis)

    def distribution(T, t):
        x, y = (-s * t).exp(), (-f * t).exp()
        d = offset(T)
        slow = project(d)
        return [pi[i] + y * d[i] + (x - y) * slow[i] for i in I]

    def entropy(T, t):
        p = distribution(T, t)
        kl = sum(p[i] * (p[i] / pi[i]).ln() for i in I)
        direct = sum(E[i] * (p[i] - pi[i]) / bath + p[i] * p[i].ln()
                     - pi[i] * pi[i].ln() for i in I)
        need(abs(kl - direct) < D("1e-59"), "Eq. 5 / KL disagreement")
        return kl

    def delta(t):
        return entropy(hot, t) - entropy(cold, t)

    outer = D(1000) if cooling else D("0.02")
    peak = root(slope, *sorted([outer, bath]))
    a, b = coeff(cold), coeff(hot)
    times = [D(0), D(20) / f]
    if cooling:
        cross = root(delta, D(0), D(20) / f)
        times += [cross - D(".00001"), cross, cross + D(".00001"), D(9)]
        need(abs(a) > abs(b), "cooling slow ordering")
    else:
        times += [D(".25"), D(".5"), D(".75"), D(1)]
    residual = max(abs(u - v) for T in (cold, hot) for t in times
                   for u, v in zip(uniformize(E, B, bath, gibbs(E, T), t), distribution(T, t)))
    need(residual < D("1e-54"), "uniformization disagreement")
    out = {
        "R_over_Gamma": R, "pi_bath": pi, "lambda_over_Gamma": [D(0), -s, -f],
        "slow_axis": axis, "a_cold": a, "a_hot": b, "a_at_extremum": coeff(peak),
        "T_extremum": peak,
        "uniformization_max_error": residual,
        "samples_tau_KLcold_KLhot_difference_hot_minus_cold":
            [[t, entropy(cold, t), entropy(hot, t), delta(t)] for t in sorted(times)],
    }
    if cooling:
        out.update(Gamma_t_cross=cross, KL_at_cross=entropy(hot, cross),
                   a_at_infinite_T=dot([D(1) / 3 - z for z in pi], axis),
                   derivative_at_printed_extremum=slope(D(".418")),
                   derivative_at_cold=slope(cold))
    else:
        # g(z) is decreasing. Each p_i(t)/pi_i stays within its initial range.
        def g(z):
            return ((1 + z) * (1 + z).ln() - z) / (z * z)

        def fast_square(T):
            return dot(offset(T), offset(T)) - coeff(T) * coeff(T)

        upper_c = max(x / y for x, y in zip(offset(cold), pi))
        lower_h = min(x / y for x, y in zip(offset(hot), pi))
        slow_ratio = (a / b) ** 2
        fast_ratio = fast_square(cold) / fast_square(hot)
        bound = min(slow_ratio, fast_ratio) * g(upper_c) / g(lower_h)
        out.update(max_z_cold=upper_c, min_z_hot=lower_h, slow_squared_ratio=slow_ratio,
                   fast_squared_ratio=fast_ratio, KL_cold_over_hot_lower_bound=bound)
        need(bound > 1, "no all-time heating separation certified")
    return out


def run():
    data = json.loads(Path(__file__).with_name("inputs.json").read_text())
    with localcontext() as ctx:
        ctx.prec = 72
        return {k: study(data[k]) for k in ("cooling", "heating")}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, default=lambda x: format(x, ".23g")))
