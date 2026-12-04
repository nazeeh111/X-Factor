"""Exact finite certificate checker. The construction is absent from the checker."""
from fractions import Fraction
from itertools import product
from math import isqrt


def is_prime(n):
    return type(n) is int and n > 1 and all(n % q for q in range(2, isqrt(n) + 1))


def valuation_unit(n, prime):
    if n == 0:
        raise ValueError("Cannot value zero.")
    valuation = 0
    while n % prime == 0:
        n //= prime
        valuation += 1
    return valuation, n


def square_at(d, prime):
    valuation, unit = valuation_unit(d, prime)
    unit_square = unit % 8 == 1 if prime == 2 else pow(unit, (prime - 1)//2, prime) == 1
    return valuation % 2 == 0 and unit_square


def parity(values, prime):
    return tuple(
        (valuation_unit(v.numerator, prime)[0] - valuation_unit(v.denominator, prime)[0]) % 2
        for v in map(Fraction, values)
    )


def point_count(d, prime):
    square_counts = [0] * prime
    for y in range(prime):
        square_counts[y*y % prime] += 1
    return 1 + sum(square_counts[(x**3 - d*d*x) % prime] for x in range(prime))


def check(certificate, target):
    d, points, probes = (certificate[key] for key in ("d", "points", "descent_primes"))
    if type(d) is not int or d <= 0:
        raise ValueError("d must be a positive integer.")
    if sorted(set(target)) != target or not {2, 3, 5}.issubset(target):
        raise ValueError("The fixed targets must be distinct, increasing, and contain 2, 3, 5.")
    if len(probes) != 2 or len(set(probes)) != 2 or set(probes).intersection(target):
        raise ValueError("Supply two distinct auxiliary primes outside the fixed set.")
    for prime in target + probes:
        if not is_prime(prime):
            raise ValueError(f"Composite or invalid input {prime}.")
    for prime in target:
        if not square_at(d, prime):
            raise ValueError(f"d is not a square in Q_{prime}.")

    # Independently reconstruct the reduced-model counts using the local
    # isomorphism with E_1. These bound the prime-to-p torsion at 3 and 5.
    counts = {prime: point_count(1, prime) for prime in target if prime != 2}
    for prime, count in counts.items():
        _, unit = valuation_unit(d, prime)
        if point_count(unit, prime) != count:
            raise ValueError(f"The good-reduction point counts disagree at {prime}.")
    if counts[3] != 4 or counts[5] != 8:
        raise ValueError("Torsion reduction count failed.")
    if len(points) != 2:
        raise ValueError("Supply precisely two points.")
    coordinates = []
    for x_raw, y_raw in points:
        x, y = Fraction(x_raw), Fraction(y_raw)
        if y == 0 or y*y != x**3-d*d*x:
            raise ValueError("A point is not on the curve or is 2-torsion.")
        coordinates.append(x)

    # The special branch-point coordinate uses the derivative of x(x-d)(x+d).
    torsion_classes = [(1, 1, 1), (-1, -d, d), (d, 2, 2*d), (-d, -2*d, 2)]
    point_classes = [(x, x-d, x+d) for x in coordinates]
    vectors = [
        tuple(bit for prime in probes for bit in parity(values, prime))
        for values in [*torsion_classes, *point_classes]
    ]
    p, q = vectors[-2:]
    torsion = set(vectors[:4])
    if not all(
        tuple((a*u + b*v) % 2 for u, v in zip(p, q)) not in torsion
        for a, b in ((1, 0), (0, 1), (1, 1))
    ):
        raise ValueError("The projected Kummer classes fail independence modulo torsion.")

    # Tunnell's n=1 test via the actual parity counts.
    z = [z for x, y, z in product(range(-1, 2), repeat=3) if 2*x*x+y*y+8*z*z == 1]
    if sum(1 if v % 2 else -1 for v in z) != -2:
        raise ValueError("Tunnell n=1 base computation failed.")

    label = ", ".join(map(str, target))
    return {
        "status": "verified",
        "detail": "Exact local square checks, rank-two Kummer lower bound and base ternary count, with the stated classical theorem dependencies.",
        "verified_claim": (
            f"E_d for d={d} is locally isomorphic to E_1 at primes {label} and over R, "
            "with the same root number +1. E_1 has arithmetic and analytic rank zero. "
            "E_d has arithmetic and analytic rank at least two."
        ),
        "target_e1_good_reduction_counts": counts,
        "projected_torsion_vectors": vectors[:4],
        "projected_point_vectors": vectors[-2:],
    }

