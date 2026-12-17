"""Compare integer CSVs and test Section 3 on exact rational boundary cases.

Usage from a fresh working directory containing evidence/
    python3 evidence/check.py results.csv crosscheck.csv small.csv
The analytic proof in report.md does not rely on a finite sample.
"""
from collections import Counter
from csv import DictReader
from fractions import Fraction as R
from math import floor
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Assertions required")


def table(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(DictReader(stream))


def compare(primary, independent, small):
    main = table(primary)
    second = table(independent)
    short = table(small)
    assert main == table(Path(__file__).with_name("results.csv"))
    assert short == table(Path(__file__).with_name("small.csv"))
    assert len(main) == len(second) == 253
    for Q, (row, again) in enumerate(zip(main, second), 3):
        assert int(row["Q"]) == Q
        assert len(again) == 12 and all(row[k] == v for k, v in again.items())
    assert len(short) == 6
    for rows, columns in (
        (main, ["cells", "negative_bound", "survivors", "raw_offsets", "primitive_ranges",
                "eligible_offsets", "sum_L", "sum_D", "sum_E"]),
        (short, ["bad_a", "bad_b", "bad_c", "eligible", "noncoprime",
                 "c_not_multiple_of_m", "sum_L", "sum_D", "sum_E"]),
    ):
        print(" ".join(f"{k}={sum(int(row[k]) for row in rows)}" for k in columns))
    print("Final surviving Q", max(int(row["Q"]) for row in main if int(row["survivors"])))


def boundary(Q, z, r):
    """Use exact arithmetic, including at equality of a rounding threshold."""
    U = Q-z
    N = U/r
    assert 1 < r < U and 0 < z < min(8, 1+12*r/Q)
    scale = z.denominator * r.denominator
    origin, step = int(z*scale), int(r*scale)
    sy, sjy, twice_F = 0, 0, 0
    active = []
    for j in range(floor(N)+1):
        level, rem = divmod(origin+step*j, scale)
        n = Q-level
        if n:
            active.append(n)
        sy += rem
        sjy += j*rem
        twice_F += n*(3*n-2*Q-1)
    phi = 2*r*twice_F/U**2
    C = 1+2*z
    weighted = (4*sy-6*sjy/N)*2/N/scale
    assert phi >= r-C+weighted-(C*(1+1/(4*N))+C*C*(1+1/N)/(6*r))/N
    if r >= 2:
        branch = "wide"
    else:
        alpha = r-1
        lam = alpha*N
        if lam >= 3:
            branch = "many"
            assert weighted >= 1-5*alpha/3-4/N-R(3, 2)/lam
        else:
            branch = "few"
            u = z % 1
            K = floor(u+lam)
            skipped = [1+floor(U-r*(k-u)/alpha) for k in range(1, K+1)]
            if z >= 1:
                skipped.append(Q)
            assert sorted(skipped+active) == list(range(1, Q+1))
            if z <= R(1, 4):
                assert twice_F >= 0
    if twice_F < 0:
        assert phi + 3*z/(1+3*z/Q) >= 24/N
    return branch, twice_F < 0


def test_boundaries():
    counts = Counter()
    for Q in [256, 257, 258, 511, 1024, 4097]:
        eps = R(1, Q**3)
        for z0 in [0, R(1, 4), R(1, 2), 1, 1+R(10, Q), R(3, 2), 7]:
            for z in [z0-eps, R(z0), z0+eps]:
                U = Q-z
                u = z % 1
                ratios = {R(5, 4), R(3, 2), 2-eps, R(2), 2+eps, R(4), U/2, U-eps}
                for lam0 in [0, 1-u, 2-u, 3-u, 3]:
                    for lam in [lam0-eps, lam0, lam0+eps]:
                        ratios.add(U/(U-lam))
                for r in ratios:
                    if 1 < r < U and 0 < z < min(8, 1+12*r/Q):
                        counts[boundary(Q, z, r)] += 1
    assert sum(counts.values()) > 1000
    print("Exact Section 3 boundary tests", sorted(counts.items()))


def family():
    # Direct generation with no residue compression, at all six gaps.
    tested = 0
    for q in range(4, 33):
        for d in range(1, 7):
            m = 100*q**3+1
            a, b, c = m+d, 2*m+q*d+1, q*m-1
            known = {0}
            for g in (m, a, b):
                assert g not in known
                known = {v for start in known for v in range(start, c+m, g)}
            assert c-1 not in known
            L = sum(v < c for v in known)
            D = len(known)-L
            E = 3*L-q*D+q*m-c
            t = (q+1)//2
            assert E == 1+t*(t+1)//2
            assert L > 12 and 3*L < c and c-L > 100
            assert 3*a < c+m and b < c+m-a and (q-1)*b >= c
            tested += 1
    print("Section 6 direct generations", tested)


if __name__ == "__main__":
    compare(*sys.argv[1:])
    test_boundaries()
    family()
