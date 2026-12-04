"""Compare the reported Lu–Raz turning point with the printed model parameters."""

import argparse
import json
import sys
from decimal import Decimal as D, localcontext

sys.dont_write_bytecode = True
from replicate_lu_raz import WORK, build_generator, require, spectral_rates


def cross(u, v):
    return [u[(i + 1) % 3] * v[(i + 2) % 3] - u[(i + 2) % 3] * v[(i + 1) % 3]
            for i in range(3)]


def turning_point(data, precision):
    with localcontext() as ctx:
        ctx.prec = precision
        energies = list(map(D, data["energies"]))
        scale = energies[1]
        require(energies == [0, scale, 7 * scale], "This derivative assumes energies (0,E,7E).")
        bath = D(data["temperatures"]["bath"])
        barriers = {pair: D(value) for pair, value in data["barriers"].items()}
        q = build_generator(energies, barriers, bath)
        slow, _ = spectral_rates(q)
        # A null vector of Q^T + slow I is a left slow eigenfunction of Q.
        shifted = [[q[j][i] + (slow if i == j else 0) for j in range(3)] for i in range(3)]
        basis = max((cross(shifted[i], shifted[j]) for i in range(3) for j in range(i)),
                    key=lambda x: max(map(abs, x)))
        g = [v / (basis[1] - basis[0]) for v in basis]
        residual = max(abs(sum(a*b for a, b in zip(row, g))) for row in shifted)
        require(residual < D(10)**-(precision - 7), "Left eigenvector residual is too large.")

        # The derivative of [g0 + g1*x + g2*x^7]/[1+x+x^7] has this numerator.
        coefficients = [g[1] - g[0], 7*(g[2] - g[0]), 6*(g[2] - g[1])]

        def derivative_numerator(x):
            return coefficients[0] + coefficients[1]*x**6 + coefficients[2]*x**7

        left, right = (-scale / bath).exp(), D(1)
        require(max(6*coefficients[1] + 7*coefficients[2]*x for x in (left, right)) < 0,
                "The derivative numerator is not strictly decreasing above the bath.")
        require(derivative_numerator(left) > 0 > derivative_numerator(right),
                "No sign change above the bath was found.")
        while right - left > D("1e-24"):
            middle = (left + right) / 2
            if derivative_numerator(middle) > 0:
                left = middle
            else:
                right = middle
        lo, hi = (-scale / x.ln() for x in (left, right))
        reported = D("0.418")
        reported_x = (-scale / reported).exp()
        return {
            "precision_digits": precision,
            "normalized_polynomial_coefficients_x_0_6_7": [format(v, ".16E") for v in coefficients],
            "turning_point_T": format((lo + hi) / 2, ".16f"),
            "printed_model_turning_point_bracket": [format(v, ".25f") for v in (lo, hi)],
            "derivative_numerator_at_reported_T": format(derivative_numerator(reported_x), ".16E"),
            "left_eigenvector_max_residual": format(residual, ".3E"),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--precision", type=int, default=60)
    args = parser.parse_args()
    if args.precision < 40:
        parser.error("choose at least 40 decimal digits")
    data = json.loads((WORK / "lu_raz_fig2.json").read_text(encoding="utf-8"))
    print(json.dumps(turning_point(data, args.precision), indent=2))


if __name__ == "__main__":
    main()
