"""Independent rational-interval check of Petkov (2026), Proposition 4."""

import json
import sys
from dataclasses import dataclass
from fractions import Fraction as Q

from itertools import combinations

from check_omega import OBJECTIVE, check_generator, generator_from_rates, require

CLAIM = (
    "Petkov's rational moderate-parameter variant (Proposition 4) separately refutes "
    "finite-temperature O12: the relative overlap inversion exceeds 1.22 percent, "
    "the slow nonzero eigenvalue is simple, and the four original triplets fail "
    "their applicable Eq. (3) tests."
)

BRACKETS = [
    ("-1.2199282300", "-1.2199282299"),
    ("-6.1258309069", "-6.1258309068"),
    ("-36.2712922746", "-36.2712922745"),
]


@dataclass(frozen=True)
class Interval:
    low: Q
    high: Q

    @classmethod
    def point(cls, value):
        return cls(value, value)

    def __add__(self, other):
        return Interval(self.low + other.low, self.high + other.high)

    def __sub__(self, other):
        return Interval(self.low - other.high, self.high - other.low)

    def __mul__(self, other):
        products = [x * y for x in (self.low, self.high) for y in (other.low, other.high)]
        return Interval(min(products), max(products))

    def __truediv__(self, other):
        require(other.high < 0 or other.low > 0, "interval division by a possible zero")
        return self * Interval(1 / other.high, 1 / other.low)


def determinant(matrix):
    if len(matrix) == 1:
        return matrix[0][0]
    result = matrix[0][0] - matrix[0][0]
    for col, entry in enumerate(matrix[0]):
        minor = [row[:col] + row[col + 1:] for row in matrix[1:]]
        term = entry * determinant(minor)
        result = result - term if col % 2 else result + term
    return result


def lhs(matrix, eigenvalue):
    return [
        [entry - eigenvalue if i == j else entry for j, entry in enumerate(row)]
        for i, row in enumerate(matrix)
    ]


def mode_interval(matrix, bracket):
    coefficients = lhs([[Interval.point(x) for x in row] for row in zip(*matrix)], bracket)
    block = [row[1:] for row in coefficients[1:]]
    rhs = [Interval.point(Q(0)) - row[0] for row in coefficients[1:]]
    denominator = determinant(block)
    mode = [Interval.point(Q(1))]
    for col in range(3):
        transformed = [row[:col] + [b] + row[col + 1:] for row, b in zip(block, rhs)]
        mode.append(determinant(transformed) / denominator)
    # A nonsingular three-row block and det(M^T-lambda I)=0 force the omitted row.
    return mode


def reproduce(brackets=BRACKETS, hotter=Q(499, 500), cooler=Q(179, 180)):
    n = [0, 1, 13, 150]
    base = Q(19, 21)
    require(0 < base < cooler < hotter < 1, "invalid initial temperature order")
    q = [base**i for i in n]
    d = ["0.01646", "2.504", "2.648", "29.12", "2.928", "3.044"]
    rates = [[Q(0) for _ in n] for _ in n]
    for (i, j), conductance in zip(combinations(range(4), 2), map(Q, d)):
        rates[i][j], rates[j][i] = q[i] * conductance, q[j] * conductance
    M = generator_from_rates(rates)
    check_generator(M, q)

    margins = []
    for i, j, k in combinations(range(4), 3):
        a, b, c = M[i][j], M[i][k], M[j][k]
        x, y = q[j] / q[i], q[k] / q[j]
        require(a * (1 + x) != b + c, "branch threshold is ambiguous")
        upper = a * (1 + x) < b + c
        residual = b * (1 + x * y / 2) - c * (1 + y / 2) - a * (1 - x) if upper else b * x - c
        require(residual < 0, f"applicable triplet condition passes for {i + 1}{j + 1}{k + 1}")
        margins.append(-residual / max(a, b, c))
    require(min(margins) > Q(1, 1000), "reported relative triplet margin fails")

    intervals = [Interval(Q(lo), Q(hi)) for lo, hi in brackets]
    require(len(intervals) == 3, "expected three nonzero eigenvalue brackets")
    ceiling = Q(0)
    for interval in intervals:
        require(interval.low < interval.high < ceiling, "eigenvalue brackets overlap or are unordered")
        endpoints = [determinant(lhs(M, z)) for z in (interval.low, interval.high)]
        require(endpoints[0] * endpoints[1] < 0, "eigenvalue bracket has no sign change")
        ceiling = interval.low
    # Column sums give eigenvalue 0, so four distinct real roots account for the spectrum.
    mode = mode_interval(M, intervals[0])

    def overlap(initial_base):
        boltzmann = [initial_base**i for i in n]
        probs = [x / sum(boltzmann) for x in boltzmann]
        return sum((f * Interval.point(p) for f, p in zip(mode, probs)), Interval.point(Q(0)))

    hot_overlap, cool_overlap = overlap(hotter), overlap(cooler)
    require(hot_overlap.high < 0 and cool_overlap.high < 0, "overlap signs not established")
    gap = hot_overlap - cool_overlap
    require(gap.low > 0, "hot-side overlap inversion fails")
    ratio = gap / (Interval.point(Q(0)) - hot_overlap)
    require(ratio.low > Q(122, 10000), "relative overlap inversion does not exceed 1.22 percent")
    escape = -M[0][0]
    require(escape + intervals[0].high < 0, "ground escape is not below the spectral gap")
    # Positivity of the gap and zero overlap at the bath put a maximum inside
    # the compact interval bounded by the positive hot and bath temperatures.
    return {
        "bath_top_weight": float(q[-1]),
        "minimum_relative_triplet_margin": float(min(margins)),
        "eigenvalue_brackets": brackets,
        "gap_lower_bound_rounded": float(gap.low),
        "relative_gap_lower_bound_rounded": float(ratio.low),
        "ground_escape_plus_slow_eigenvalue_upper_bound_rounded": float(escape + intervals[0].high),
    }


def run_controls():
    failures = {}
    for label, arguments, expected in [
        ("incorrect spectral interval", {"brackets": [("-1.19", "-1.18"), *BRACKETS[1:]]}, "no sign change"),
        ("no initial amplitude inversion", {"hotter": Q(960, 1000), "cooler": Q(950, 1000)}, "inversion fails"),
    ]:
        try:
            reproduce(**arguments)
        except ValueError as error:
            require(expected in str(error), f"control {label!r} failed at the wrong check: {error}")
            failures[label] = str(error)
        else:
            raise ValueError(f"control {label!r} was accepted")
    return failures


def main():
    if "--xfactor" in sys.argv:
        payload = json.load(sys.stdin)
        expected = {"witness": "petkov-proposition-4"}
        if payload.get("objective") != OBJECTIVE or payload.get("response", {}).get("certificate") != expected:
            print(json.dumps({"status": "unresolved", "detail": "objective or certificate mismatch"}))
            return
    try:
        result = {
            "status": "verified",
            "detail": "Exact rational checks and rational intervals verified Petkov Proposition 4.",
            "verified_claim": CLAIM,
            "calculations": reproduce(),
            "negative_controls": run_controls(),
        }
    except (ValueError, ZeroDivisionError) as error:
        if "--xfactor" not in sys.argv:
            raise
        result = {"status": "unresolved", "detail": str(error)}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
