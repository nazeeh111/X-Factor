"""Recompute the Omega O12 witness using fractions and two spectral invariants."""

import json
import sys
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

OBJECTIVE = "https://openquantumproblems.com/p/O12"
CERTIFICATE = "omega-witness-v1"
CLAIM = (
    "The Omega Institute four-state witness refutes O12 at finite bath temperature. "
    "All four original triplets strictly fail both Eq. (3) inequalities. "
    "The reversible generator has simple slowest nonzero eigenvalue -1, "
    "and the absolute slow-mode overlap reaches a maximum strictly above the bath temperature."
)
LEVELS = range(4)
PAIRS = tuple(combinations(LEVELS, 2))
FIXTURE = Path(__file__).with_name("omega-witness.json")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def weights(base, energies):
    return [base**n for n in energies]


def generator_from_rates(rates):
    return [
        [
            -(sum(rates[k][j] for k in LEVELS if k != j)) if i == j else rates[i][j]
            for j in LEVELS
        ]
        for i in LEVELS
    ]


def check_generator(generator, bath):
    require(all(sum(column) == 0 for column in zip(*generator)), "nonzero column sum")
    require(
        all(generator[i][j] > 0 for i in LEVELS for j in LEVELS if i != j),
        "nonpositive transition rate",
    )
    require(
        all(generator[i][j] * bath[j] == generator[j][i] * bath[i] for i, j in PAIRS),
        "detailed balance fails",
    )
    require(all(dot(row, bath) == 0 for row in generator), "bath is not stationary")


def check_triplets(generator, bath):
    diagnostics = {}
    for i, j, k in combinations(LEVELS, 3):
        x, y = bath[j] / bath[i], bath[k] / bath[j]
        low, high, middle = generator[i][j], generator[i][k], generator[j][k]
        branch = (high + middle) / (low * (1 + x))
        first = high * (1 + x * y / 2) - middle * (1 + y / 2) - low * (1 - x)
        second = high * x - middle
        label = f"{i + 1}{j + 1}{k + 1}"
        require(first < 0 and second < 0, f"triplet {label} does not fail both branches")
        diagnostics[label] = {
            "kappa": float(branch),
            "residual_k_ge_1": float(first),
            "residual_k_le_1": float(second),
        }
    return diagnostics


def check_spectrum(generator, mode, eigenvalue):
    require(any(mode), "zero mode supplied as eigenvector")
    require(eigenvalue < 0, "claimed slow eigenvalue must be negative")
    require(
        [dot(mode, column) for column in zip(*generator)]
        == [eigenvalue * value for value in mode],
        "claimed slow left eigenvector identity fails",
    )
    # Detailed balance makes the matrix similar to a real symmetric one.
    # With 0 and eigenvalue already known, the remaining two roots are real.
    trace = sum(generator[i][i] for i in LEVELS)
    trace_square = sum(generator[i][j] * generator[j][i] for i in LEVELS for j in LEVELS)
    root_sum = trace - eigenvalue
    root_product = (root_sum**2 - (trace_square - eigenvalue**2)) / 2
    shifted_sum = root_sum - 2 * eigenvalue
    shifted_product = root_product - eigenvalue * root_sum + eigenvalue**2
    require(shifted_sum < 0 and shifted_product > 0, "claimed mode is not strictly slowest")
    require(root_sum**2 - 4 * root_product > 0, "remaining modes are not distinct")
    return float(shifted_sum), float(shifted_product)


def check(fixture):
    require(
        fixture["energy_unit"] == "ln(16)"
        and Q(fixture["bath_inverse_temperature"]) == 1
        and Q(fixture["bath_base"]) == Q(1, 16),
        "bath data do not match the Gibbs parameterization",
    )
    n = fixture["energy_multipliers"]
    require(len(n) == 4 and n[0] == 0 and n == sorted(set(n)), "unordered energy levels")
    bath_base = Q(fixture["bath_base"])
    bath = weights(bath_base, n)
    g = list(map(Q, fixture["g"]))
    require(len(g) == 4 and g[0] == 0 and min(g) >= 0, "invalid mode ansatz")
    mu = dot(g, bath) / sum(bath)
    mode = [value - mu for value in g]
    rates = [[Q() for _ in LEVELS] for _ in LEVELS]
    coefficients = fixture["down_rate_coefficients_for_1_mu_r"]
    require(len(coefficients) == 6 and all(len(row) == 3 for row in coefficients), "bad rates")
    for (i, j), row in zip(PAIRS, coefficients):
        rates[i][j] = dot(map(Q, row), (1, mu, bath[-1]))
        rates[j][i] = rates[i][j] * bath[j] / bath[i]
    generator = generator_from_rates(rates)
    check_generator(generator, bath)
    triplets = check_triplets(generator, bath)
    shifted_sum, shifted_product = check_spectrum(generator, mode, Q(-1))

    cooler = Q(fixture["initial_cooler_base"])
    hotter = Q(fixture["initial_hot_base"])
    require(0 < bath_base < cooler < hotter < 1, "initial temperatures are not ordered")

    def overlap(base):
        initial = weights(base, n)
        return dot(mode, initial) / sum(initial)

    near = abs(overlap(cooler))
    far = abs(overlap(hotter))
    at_infinite_temperature = abs(overlap(Q(1)))
    require(overlap(bath_base) == 0, "bath overlap is not zero")
    require(near > far, "direct hot-side inversion fails")
    require(near > at_infinite_temperature, "infinite-temperature boundary not excluded")
    # For x in [0,x_b], the uncentered mean is between 0 and dot(g,bath).
    # This follows from g>=0, monotonicity of x^n and a denominator at least 1.
    cold_side_bound = max(abs(-mu), abs(dot(g, bath) - mu))
    require(near > cold_side_bound, "cold-side bound does not locate the maximum")
    # Continuity on [0,1] now locates a global maximum strictly inside (x_b,1).
    return {
        "triplets": triplets,
        "shifted_remaining_root_sum": shifted_sum,
        "shifted_remaining_root_product": shifted_product,
        "overlap_cooler": float(near),
        "overlap_hotter": float(far),
        "overlap_infinite_temperature": float(at_infinite_temperature),
        "cooler_minus_hotter": float(near - far),
        "cold_side_overlap_bound": float(cold_side_bound),
        "normalization": "rho = f^T pi, proportional to b_2 by a fixed nonzero scale",
    }


def run_controls(fixture):
    controls = {
        "branch-matching triplet": (
            {**fixture, "down_rate_coefficients_for_1_mu_r": [
                *fixture["down_rate_coefficients_for_1_mu_r"][:2],
                ["10", "0", "0"], *fixture["down_rate_coefficients_for_1_mu_r"][3:],
            ]},
            "triplet 124",
        ),
        "incorrect slow left mode": ({**fixture, "g": ["0", "1", "2/3", "1/2"]}, "eigenvector"),
        "nonpositive rate": (
            {**fixture, "down_rate_coefficients_for_1_mu_r": [
                *fixture["down_rate_coefficients_for_1_mu_r"][:5], ["0", "0", "0"],
            ]},
            "nonpositive",
        ),
        "swapped temperatures": (
            {**fixture, "initial_hot_base": fixture["initial_cooler_base"],
             "initial_cooler_base": fixture["initial_hot_base"]},
            "temperatures are not ordered",
        ),
        "no inversion": (
            {**fixture, "initial_hot_base": "1/4", "initial_cooler_base": "1/8"},
            "inversion fails",
        ),
    }
    outcome = {}
    for name, (mutated, expected) in controls.items():
        try:
            check(mutated)
        except ValueError as error:
            require(expected in str(error), f"control {name!r} failed at the wrong check: {error}")
            outcome[name] = str(error)
        else:
            raise ValueError(f"control {name!r} was accepted")
    # A reversible generator with two independent pair modes at -2 and -3
    # and a collective mode at -1. Supplying the -2 eigenpair must fail
    # even though its left eigenvector identity holds exactly.
    faster_mode_generator = [
        [Q(-5, 4), Q(3, 4), Q(1, 4), Q(1, 4)],
        [Q(3, 4), Q(-5, 4), Q(1, 4), Q(1, 4)],
        [Q(1, 4), Q(1, 4), Q(-7, 4), Q(5, 4)],
        [Q(1, 4), Q(1, 4), Q(5, 4), Q(-7, 4)],
    ]
    check_generator(faster_mode_generator, [Q(1)] * 4)
    check_spectrum(faster_mode_generator, [1, 1, -1, -1], Q(-1))
    try:
        check_spectrum(faster_mode_generator, [1, -1, 0, 0], Q(-2))
    except ValueError as error:
        require("not strictly slowest" in str(error), f"wrong spectral failure: {error}")
        outcome["valid but faster eigenmode"] = str(error)
    else:
        raise ValueError("control 'valid but faster eigenmode' was accepted")
    return outcome


def main():
    fixture = json.loads(FIXTURE.read_text())
    if "--xfactor" in sys.argv:
        payload = json.load(sys.stdin)
        if payload.get("objective") != OBJECTIVE:
            result = {"status": "unresolved", "detail": "objective mismatch"}
        elif payload.get("response", {}).get("certificate") != {"witness": CERTIFICATE}:
            result = {"status": "unresolved", "detail": "certificate mismatch"}
        else:
            try:
                calculations = check(fixture)
                controls = run_controls(fixture)
                result = {
                    "status": "verified",
                    "detail": "Exact rational computation and all negative controls passed.",
                    "verified_claim": CLAIM,
                    "calculations": calculations,
                    "negative_controls": controls,
                }
            except (KeyError, ValueError, ZeroDivisionError) as error:
                result = {"status": "unresolved", "detail": str(error)}
    else:
        result = {"checked_claim": CLAIM, "calculations": check(fixture), "negative_controls": run_controls(fixture)}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
