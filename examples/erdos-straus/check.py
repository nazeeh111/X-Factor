"""Check finite covering and sharp cutoffs without invoking the producer."""

import csv
import gzip
from itertools import product, zip_longest
import json
from math import gcd, isqrt
from pathlib import Path
import sys

OBJECTIVE = "https://mathworld.wolfram.com/Erdos-StrausConjecture.html"
LIMIT = 100_000_000
ROOT = Path(__file__).resolve().parent
MODULUS = 840
RESIDUES = {r * r % MODULUS for r in range(MODULUS) if gcd(r, MODULUS) == 1}
COLUMNS = ["p", "d_any", "u_any", "k_any", "d_two", "u_two", "k_two"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def residual_primes():
    """Generate the specified set by an odd-only Eratosthenes sieve."""
    n_odds = LIMIT // 2
    sieve = bytearray(b"\x01") * n_odds
    sieve[0] = 0
    for odd in range(3, isqrt(LIMIT - 1) + 1, 2):
        if sieve[odd // 2]:
            start = odd * odd // 2
            count = 1 + (n_odds - 1 - start) // odd
            sieve[start::odd] = bytes(count)
    for block in range(0, LIMIT, MODULUS):
        for residue in sorted(RESIDUES):
            p = block + residue
            if p < LIMIT and sieve[p // 2]:
                yield p


def factor(number):
    """Trial division of small factors, independent of the producer's SPF."""
    exponents = []
    divisor = 2
    while divisor * divisor <= number:
        if number % divisor == 0:
            exponent = 0
            while number % divisor == 0:
                number //= divisor
                exponent += 1
            exponents.append((divisor, exponent))
        divisor = 3 if divisor == 2 else divisor + 2
    if number > 1:
        exponents.append((number, 1))
    return exponents


def check_witness(p, d, u, k, support_bound):
    require(d > 0 and (p + d) % 4 == 0, f"invalid shift at {p}")
    x = (p + d) // 4
    require(0 < x < p and u > 0 and x * x % u == 0 and k in (0, 1),
            f"invalid divisor or prime exponent at {p}")
    base = p * x
    y, y_rem = divmod(base + u * p ** k, d)
    z, z_rem = divmod(base + (x * x // u) * p ** (2 - k), d)
    require(y_rem == z_rem == 0 and min(y, z) >= x and
            4 * x * y * z == p * (x * y + y * z + z * x),
            f"invalid Egyptian fraction at {p}, shift {d}")
    if support_bound is not None:
        # Prime support of u/x after cancellation equals the number of
        # changed exponents. Both reduced factors divide x.
        common = gcd(u, x)
        support = len(factor(u // common)) + len(factor(x // common))
        require(support <= support_bound, f"support {support} at {p}, shift {d}")
    return x, y, z


def has_solution(p, d, support_bound):
    """Exhaust all positive factor pairs of (px)^2 at one fixed shift."""
    x = (p + d) // 4
    require(0 < x < p, "lower-bound witness shift outside coprime range")
    base = p * x
    prime_factors = factor(x)
    choices = [range(2 * e + 1) for _, e in prime_factors]
    for exponents in product(*choices):
        support = sum(f != e for f, (_, e) in zip(exponents, prime_factors))
        if support_bound is not None and support > support_bound:
            continue
        u = 1
        for f, (q, _) in zip(exponents, prime_factors):
            u *= q ** f
        # Use all three p-exponents. Unlike the generator this does not
        # use the symmetry reduction or recursively prune the divisor tree.
        for k in range(3):
            left = u * p ** k
            right = base * base // left
            y, yr = divmod(base + left, d)
            z, zr = divmod(base + right, d)
            if yr == zr == 0 and min(y, z) >= x:
                require(4 * x * y * z == p * (x * y + y * z + z * x),
                        "factorization mismatch")
                return True
    return False


def verify(packet):
    require(packet["objective"] == OBJECTIVE, "objective mismatch")
    certificate = packet["response"]["certificate"]
    require(certificate["kind"] == "finite-shift-cutoffs-v1", "certificate kind mismatch")
    require(certificate["exclusive_prime_limit"] == LIMIT, "scope limit mismatch")
    require(certificate["modulus"] == MODULUS, "scope modulus mismatch")
    require(certificate["restricted_support"] == 2, "support rule mismatch")
    classes = certificate["classes"]
    require(set(classes) == {str(r) for r in RESIDUES}, "incomplete residue scope")
    expected = {r: classes[str(r)] for r in RESIDUES}
    counts = {r: 0 for r in RESIDUES}
    exceptions = []
    attained = set()
    with gzip.open(ROOT / "witnesses.csv.gz", "rt", newline="") as witness_file:
        rows = csv.reader(witness_file)
        require(next(rows) == COLUMNS, "witness columns mismatch")
        for p, row in zip_longest(residual_primes(), rows):
            require(p is not None and row is not None, "witness coverage differs from sieve")
            row_p, da, ua, ka, dt, ut, kt = map(int, row)
            require(p == row_p, f"expected p={p} but got p={row_p}")
            r = p % MODULUS
            bounds = expected[r]
            counts[r] += 1
            require(da <= bounds["any_shift"] and dt <= bounds["two_shift"],
                    f"claimed upper bound fails to cover witness at {p}")
            check_witness(p, da, ua, ka, None)
            check_witness(p, dt, ut, kt, 2)
            if p == bounds["any_prime"] and da == bounds["any_shift"]:
                attained.add((r, "any"))
            if p == bounds["two_prime"] and dt == bounds["two_shift"]:
                attained.add((r, "two"))
            if dt > 107:
                exceptions.append(p)
    for r in RESIDUES:
        bounds = expected[r]
        require(counts[r] == bounds["count"], f"wrong count in residue {r}")
        for name, cap in (("any", None), ("two", 2)):
            p, upper = bounds[f"{name}_prime"], bounds[f"{name}_shift"]
            require((r, name) in attained, f"lower witness absent in residue {r}, case {name}")
            for d in range(3, upper, 4):
                require(not has_solution(p, d, cap),
                        f"shift {d} beats claimed lower bound at {p}, case {name}")
    require(exceptions == [8_803_369] and expected[169]["two_prime"] == exceptions[0]
            and expected[169]["two_shift"] > 107,
            "single exception to restricted shift 107 was not established")
    total = sum(counts.values())
    any_shift = max(row["any_shift"] for row in expected.values())
    two_shift = max(row["two_shift"] for row in expected.values())
    return {"status": "partial", "detail": (
        f"Exact covering for all {total:,} residual primes below {LIMIT:,}, "
        f"with sharp class-wise minima and global cutoffs {any_shift} (unrestricted) "
        f"and {two_shift} (support at most two). Support two at shift at most 107 "
        f"fails only at {exceptions[0]:,}. The original statement quantifies all n >= 2."
    )}


def main():
    try:
        result = verify(json.load(sys.stdin))
    except (OSError, ValueError, KeyError, TypeError) as error:
        result = {"status": "unresolved", "detail": str(error)}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
