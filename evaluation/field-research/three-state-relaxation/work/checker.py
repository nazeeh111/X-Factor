"""Check one strong direct three-state Mpemba witness with rational arithmetic."""

import argparse
import json
import sys
from copy import deepcopy
from fractions import Fraction as F
from math import isqrt
from pathlib import Path

WORK = Path(__file__).resolve().parent
OBJECTIVE = "Mpemba effect in Markovian relaxation"
CLAIM = (
    "The supplied reversible three-state Gibbs quench has the strong direct "
    "Mpemba effect and exactly one strict crossing in Pearson chi-square distance."
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def gibbs(z, energies):
    weights = [z**energy for energy in energies]
    return [weight / sum(weights) for weight in weights]


def matvec(matrix, vector):
    return [sum(a * b for a, b in zip(row, vector)) for row in matrix]


def inner(u, v, pi):
    return sum(a * b / weight for a, b, weight in zip(u, v, pi))


def rational_sqrt(value):
    require(value > 0, "The generator lacks two distinct real relaxation rates.")
    root = F(isqrt(value.numerator), isqrt(value.denominator))
    require(root**2 == value, "The distinct relaxation rates must be rational.")
    return root


def modal_weights(q, p, pi, slow, fast):
    deviation = [a - b for a, b in zip(p, pi)]
    on_slow = [
        (derivative + fast * delta) / (fast - slow)
        for derivative, delta in zip(matvec(q, deviation), deviation)
    ]
    on_fast = [d - s for d, s in zip(deviation, on_slow)]
    require(
        matvec(q, on_slow) == [-slow * s for s in on_slow]
        and matvec(q, on_fast) == [-fast * f for f in on_fast],
        "Computed modal components do not satisfy the eigenvector equations.",
    )
    require(inner(on_slow, on_fast, pi) == 0, "Modal components are not orthogonal.")
    return inner(on_slow, on_slow, pi), inner(on_fast, on_fast, pi)


def classify(data):
    energies = data["energy_levels"]
    require(energies == [0, 1, 2], "The checker is scoped to energies 0,1,2.")
    z_bath, z_cold, z_hot = (
        F(data[f"boltzmann_{name}"]) for name in ("bath", "cold", "hot")
    )
    require(0 < z_bath < z_cold < z_hot < 1, "Temperatures must satisfy 0<T_b<T_c<T_h.")
    pi, cold, hot = (gibbs(z, energies) for z in (z_bath, z_cold, z_hot))
    q = [[F(x) for x in row] for row in data["column_generator"]]
    require(len(q) == 3 and all(len(row) == 3 for row in q), "Expected a 3×3 generator.")
    require(
        all(q[i][j] > 0 for i in range(3) for j in range(3) if i != j),
        "All off-diagonal rates must be positive.",
    )
    require(all(sum(col) == 0 for col in zip(*q)), "Generator columns must sum to zero.")
    require(
        all(q[i][j] * pi[j] == q[j][i] * pi[i] for i in range(3) for j in range(i)),
        "The generator violates detailed balance at the Gibbs bath.",
    )
    require(matvec(q, pi) == [0, 0, 0], "Bath distribution is not stationary.")
    rate_sum = -sum(q[i][i] for i in range(3))
    rate_product = sum(
        q[i][i] * q[j][j] - q[i][j] * q[j][i]
        for i in range(3) for j in range(i)
    )
    gap = rational_sqrt(rate_sum**2 - 4 * rate_product)
    slow, fast = (rate_sum - gap) / 2, (rate_sum + gap) / 2
    require(0 < slow < fast, "Expected positive and strictly ordered relaxation rates.")
    c_slow, c_fast = modal_weights(q, cold, pi, slow, fast)
    h_slow, h_fast = modal_weights(q, hot, pi, slow, fast)
    initial_gap = (h_slow + h_fast) - (c_slow + c_fast)
    slow_margin = c_slow - h_slow
    fast_excess = h_fast - c_fast
    outcome = "no_initial_hot_excess"
    crossing_ratio = None
    if initial_gap > 0:
        outcome = "no_reversal"
        if slow_margin > 0:
            # Factor the distance difference by exp(-2*fast*t).
            # The residual fast_excess - slow_margin*exp(2*gap*t) is strictly decreasing.
            crossing_ratio = fast_excess / slow_margin
            require(crossing_ratio > 1, "The crossing must occur at a positive time.")
            outcome = "strong" if h_slow == 0 else "weak_only"
    return {
        "outcome": outcome,
        "bath": [str(w) for w in pi],
        "cold": [str(w) for w in cold],
        "hot": [str(w) for w in hot],
        "mode_rates": [str(slow), str(fast)],
        "chi_squared_weights": {
            "cold": [str(c_slow), str(c_fast)], "hot": [str(h_slow), str(h_fast)]
        },
        "initial_hot_minus_cold": str(initial_gap),
        "slow_cold_minus_hot": str(slow_margin),
        "crossing_log_argument": str(crossing_ratio) if crossing_ratio is not None else None,
        "crossing_log_multiplier": str(1 / (2 * gap)) if crossing_ratio is not None else None,
    }


def exact_result(data):
    try:
        result = classify(data)
    except (ValueError, TypeError, KeyError, ZeroDivisionError) as exc:
        return {"status": "rejected", "detail": str(exc)}
    if result["outcome"] == "strong":
        return {"status": "verified", "detail": "Exact rational modal weights and crossing.",
                "verified_claim": CLAIM, "evidence": result}
    return {"status": "rejected", "detail": "The exact data do not certify the strong claim.",
            "evidence": result}


def controls(data):
    weak = {**data, "boltzmann_hot": "49/100"}
    none = {**data, "boltzmann_hot": "3/5"}
    nonreversible = deepcopy(data)
    # Change rates within a column: q[0,1] increases, q[1,1] decreases.
    # Positivity, time ordering and conservation survive. Detailed balance fails.
    nonreversible["column_generator"][0][1] = "92/21"
    nonreversible["column_generator"][1][1] = "-185/42"
    results = {
        "hot_off_cancellation": exact_result(weak),
        "hot_beyond_weak_region": exact_result(none),
        "nonreversible_column_mutation": exact_result(nonreversible),
    }
    require(results["hot_off_cancellation"]["evidence"]["outcome"] == "weak_only",
            "Weak control did not give the expected weaker result.")
    require(results["hot_beyond_weak_region"]["evidence"]["outcome"] == "no_reversal",
            "No-reversal control changed unexpectedly.")
    require(
        results["nonreversible_column_mutation"]["detail"]
        == "The generator violates detailed balance at the Gibbs bath.",
        "Nonreversible control no longer distinguishes detailed balance.",
    )
    require(all(item["status"] == "rejected" for item in results.values()),
            "A control was incorrectly certified as strong.")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--xfactor", action="store_true")
    mode.add_argument("--controls", action="store_true")
    options = parser.parse_args()
    if options.xfactor:
        packet = json.load(sys.stdin)
        if (
            packet.get("objective") != OBJECTIVE
            or packet.get("response", {}).get("certificate") != {"case": "exact_witness.json"}
        ):
            print(json.dumps({"status": "unresolved", "detail": "Unexpected objective or case."}))
            return 0
    data = json.loads((WORK / "exact_witness.json").read_text(encoding="utf-8"))
    result = controls(data) if options.controls else exact_result(data)
    if options.xfactor and result["status"] == "rejected":
        result["status"] = "unresolved"
    print(json.dumps(result, indent=2))
    if options.xfactor or options.controls:
        return 0
    return int(result["status"] != "verified")


if __name__ == "__main__":
    sys.exit(main())
