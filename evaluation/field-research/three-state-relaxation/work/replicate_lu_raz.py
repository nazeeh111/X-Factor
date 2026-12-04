"""Recompute the cooling ordering in Lu and Raz (2017), Fig. 2."""

import argparse
import json
from decimal import Decimal as D, localcontext
from pathlib import Path

WORK = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def matvec(matrix, vector):
    return [sum(a * b for a, b in zip(row, vector)) for row in matrix]


def gibbs(energies, temperature):
    weights = [(-energy / temperature).exp() for energy in energies]
    return [weight / sum(weights) for weight in weights]


def build_generator(energies, barriers, bath):
    rates = [[D(0) for _ in energies] for _ in energies]
    for pair, barrier in barriers.items():
        i, j = [int(symbol) - 1 for symbol in pair]
        rates[i][j] = (-(barrier - energies[j]) / bath).exp()
        rates[j][i] = (-(barrier - energies[i]) / bath).exp()
    for i in range(len(energies)):
        rates[i][i] = -sum(rates[j][i] for j in range(len(energies)))
    return rates


def relative_entropy(p, pi):
    return sum(a * (a / b).ln() for a, b in zip(p, pi))


def spectral_rates(q):
    rate_sum = -sum(q[i][i] for i in range(3))
    rate_product = sum(
        q[i][i] * q[j][j] - q[i][j] * q[j][i]
        for i in range(3) for j in range(i)
    )
    fast = (rate_sum + (rate_sum**2 - 4 * rate_product).sqrt()) / 2
    return rate_product / fast, fast


def slow_and_fast(q, p, pi, slow, fast):
    delta = [a - b for a, b in zip(p, pi)]
    first = [
        (vel + fast * d) / (fast - slow)
        for vel, d in zip(matvec(q, delta), delta)
    ]
    return first, [d - s for d, s in zip(delta, first)]


def propagate(equilibrium, modes, time, slow, fast):
    a, b = (-slow * time).exp(), (-fast * time).exp()
    return [p + a * s + b * f for p, s, f in zip(equilibrium, *modes)]


def uniformize(q, state, time, tolerance):
    # This positive Poisson sum evaluates exp(tQ) without using eigenspaces.
    clock = max(-q[i][i] for i in range(3))
    step = [
        [D(i == j) + q[i][j] / clock for j in range(3)]
        for i in range(3)
    ]
    mean = time * clock
    term_weight = (-mean).exp()
    values = [term_weight * x for x in state]
    index = 0
    while True:
        next_ratio = mean / (index + 1)
        if next_ratio < 1:
            # Successive ratios decrease, so a geometric series bounds the tail.
            tail = term_weight * next_ratio / (1 - next_ratio)
            if tail < tolerance:
                return values, tail
        index += 1
        term_weight *= next_ratio
        state = matvec(step, state)
        values = [x + term_weight * p for x, p in zip(values, state)]


def replicate(data, precision):
    with localcontext() as ctx:
        ctx.prec = precision
        energies = list(map(D, data["energies"]))
        bath, cold_temp, hot_temp = (D(data["temperatures"][x]) for x in ("bath", "cold", "hot"))
        barriers = {pair: D(value) for pair, value in data["barriers"].items()}
        q = build_generator(energies, barriers, bath)
        pi, p_cold, p_hot = (gibbs(energies, t) for t in (bath, cold_temp, hot_temp))
        slow, fast = spectral_rates(q)
        cold = slow_and_fast(q, p_cold, pi, slow, fast)
        hot = slow_and_fast(q, p_hot, pi, slow, fast)
        norm = lambda v: sum(x*x / y for x, y in zip(v, pi))
        ratio = norm(hot[0]) / norm(cold[0])

        def distance_gap(time):
            cold_p = propagate(pi, cold, time, slow, fast)
            hot_p = propagate(pi, hot, time, slow, fast)
            return relative_entropy(hot_p, pi) - relative_entropy(cold_p, pi)

        start = distance_gap(D(0))
        require(start > 0, "The hot state does not start farther from the bath.")
        require(0 < ratio < 1, "The slow-mode criterion for the weak effect failed.")
        left, right = D(0), D(1)
        while distance_gap(right) > 0 and right < 1024:
            right *= 2
        require(distance_gap(right) < 0, "The search did not bracket a reversal.")
        while right - left > D("1e-9"):
            mid = (left + right) / 2
            if distance_gap(mid) > 0:
                left = mid
            else:
                right = mid

        tolerance = D(10) ** -(precision // 2)
        brackets = []
        for t in (left, right):
            hot_p, hot_tail = uniformize(q, p_hot, t, tolerance)
            cold_p, cold_tail = uniformize(q, p_cold, t, tolerance)
            alternate_gap = relative_entropy(hot_p, pi) - relative_entropy(cold_p, pi)
            modal_gap = distance_gap(t)
            require(abs(alternate_gap - modal_gap) < 100 * tolerance,
                    "Independent probability propagation disagrees with the spectral path.")
            brackets.append({"time": str(t), "hot_minus_cold": format(alternate_gap, ".16E"),
                             "poisson_tail_bound": format(max(cold_tail, hot_tail), ".3E")})
        require(D(brackets[0]["hot_minus_cold"]) > 0 and D(brackets[1]["hot_minus_cold"]) < 0,
                "Independent propagation does not confirm the bracket.")

        def show(value):
            return format(value, ".16E")

        return {
            "precision_digits": precision,
            "initial_cold_entropy": show(relative_entropy(p_cold, pi)),
            "initial_hot_entropy": show(relative_entropy(p_hot, pi)),
            "slow_and_fast_rates": [show(slow), show(fast)],
            "slow_weight_hot_over_cold": show(ratio),
            "crossing_bracket": brackets,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--precision", type=int, default=60)
    args = parser.parse_args()
    if args.precision < 40:
        parser.error("choose at least 40 decimal digits")
    data = json.loads((WORK / "lu_raz_fig2.json").read_text(encoding="utf-8"))
    print(json.dumps(replicate(data, args.precision), indent=2))


if __name__ == "__main__":
    main()
