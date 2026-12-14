#!/usr/bin/env python3
"""Optional exact unconstrained-mass bounds from the same verified packet.

Requires the adjacent check.py and the Python 3.9+ standard library.
"""
import time
START = time.process_time(), time.perf_counter()

import check as c
from fractions import Fraction as F
from math import prod
import json
import struct
import sys
from pathlib import Path
from hashlib import sha256

I = range(3)
PREC = 10**25
GRID = 1 << 41


def adj(A):
    """Complex integer adjugate by cyclic cofactors, with an inverse check."""
    det = c.minors(A)[6]
    c.require(det > 0, "nonpositive determinant")
    B = []
    for i in I:
        row = []
        a, b = (i+1)%3, (i+2)%3
        for j in I:
            u, v = (j+1)%3, (j+2)%3
            x, y = c.mul(A[u][a], A[v][b])
            z, t = c.mul(A[u][b], A[v][a])
            row.append((x-z, y-t))
        B.append(row)
    for i in I:
        for j in I:
            c.require(c.dot(A[i], B[j]) == (det*int(i == j), 0), "adjugate")
    return B, det


def lower(G, d, ref, W):
    # In coordinates with Rv=e_i, B_b = A^-1+diag(w_b), T_b=B_b^-1,
    # A=XX*/sigma. M is the numerator of 27*T0 - 8*sum(T_b) over D.
    S = [c.resolvent(G, d, w) for w in W]
    factors = [d*f for N, f in [ref] + S]
    D = prod(factors)
    M = c.lin([(a*(D//q), N) for a, (N, f), q in zip((27, -8, -8, -8), [ref]+S, factors)])
    c.require(min(c.minors(M)) > 0, "strict feasibility required")
    adjM, detM = adj(M)
    adj0, det0 = adj(ref[0])
    slopes = []
    pairing = F(0)
    for (N, f), q in zip(S, factors[1:]):
        tr = sum(c.dot(N[i], adj0[i])[0] for i in I)
        pairing += F(8 * factors[0] * tr, 27 * q * det0)
        row = []
        for i in I:
            u = [c.dot(N[i], adjM[j]) for j in I]
            v, imag = c.dot(u, N[i])
            c.require(imag == 0 and v >= 0, "nonpositive multiplier")
            row.append(F(8*D*v, q*q*detM))
        slopes.append(row)
    # The maximum over a column is max(1+mu*owner, mu*largest_outside).
    # The upper bound on trace is piecewise linear. Check every breakpoint.
    constant = pairing - sum(F(*W[b][i]) * slopes[b][i] for b in I for i in I)
    lines = [(slopes[i][i], max(slopes[b][i] for b in I if b != i)) for i in I]
    def upper(mu):
        return mu*constant + sum(max(1+mu*x, mu*y) for x, y in lines)
    scales = [F(0)] + [1/(y-x) for x, y in lines if y > x]
    return 1 - min(map(upper, scales))/3


def common(G, d, ref):
    # The feasible part of the line is a closed interval containing 0.
    def feasible(t):
        W = [[(GRID-t+3*t*int(i == b), 3*GRID) for i in I] for b in I]
        return c.passes(G, d, ref, W)
    lo, hi = 0, GRID
    c.require(feasible(lo) and not feasible(hi), "line endpoints")
    while hi-lo != 1:
        m = (hi+lo)//2
        if feasible(m):
            lo = m
        else:
            hi = m
    return F(2*(GRID-hi), 3*GRID), F(2*(GRID-lo), 3*GRID)


def floor_fixed(x):
    return x.numerator * PREC // x.denominator


def ceil_fixed(x):
    return -floor_fixed(-x)


def bounds():
    rows, masses, _ = c.read_data()
    sum_lo = sum_hi = sum_clo = sum_chi = active = 0
    gap, worst, advantage = F(0), None, F(1)
    for j, (row, dense) in enumerate(zip(struct.iter_unpack("<48d", rows), struct.iter_unpack("<9d", masses))):
        G, d = c.gram(row)
        ref = c.reference(G, d)
        if c.passes(G, d, ref, c.IDENTITY):
            c.require(dense == c.DENSE_ID, "unexpected identity")
            continue
        active += 1
        W, errors = c.normalize(dense)
        lo = lower(G, d, ref, W)
        hi = c.outgoing(W)/3
        c.require(0 <= lo <= hi, f"invalid dual interval {j}")
        clo, chi = common(G, d, ref)
        c.require(hi < clo, f"failed strict comparison {j}")
        if hi-lo > gap:
            gap, worst = hi-lo, j
        advantage = min(advantage, clo-hi)
        sum_lo += floor_fixed(lo)
        sum_hi += ceil_fixed(hi)
        sum_clo += floor_fixed(clo)
        sum_chi += ceil_fixed(chi)
    def mean(x):
        return c.decimal(F(x, 16320*PREC))
    # Integer comparisons, including the published outward rounding.
    c.require(sum_lo >= 236987969 * 16320 * PREC // 10**11 and
              sum_hi <= 236995773 * 16320 * PREC // 10**11, "reported mean interval")
    c.require(sum_clo >= 570966614 * 16320 * PREC // 10**11 and
              sum_chi <= 570966615 * 16320 * PREC // 10**11, "reported common mean")
    c.require(gap <= F(337, 10**8), "reported per-bin gap")
    return {"systems": 16320, "strict_comparisons": active,
            "unrestricted_mean": [mean(sum_lo), mean(sum_hi)],
            "common_mean": [mean(sum_clo), mean(sum_chi)],
            "max_gap": c.decimal(gap), "max_gap_index": worst,
            "smallest_certified_advantage": c.decimal(advantage),
            "common_grid_denominator": GRID, "outward_rounding_denominator": PREC,
            "exact_outward_mean_brackets": {"denominator": 16320*PREC,
                                            "unrestricted": [sum_lo, sum_hi],
                                            "common": [sum_clo, sum_chi]}}


if __name__ == "__main__":
    status = "failure"
    try:
        print(json.dumps(bounds(), sort_keys=True, indent=2))
        status = "ok"
    finally:
        print(json.dumps({"status": status, "cpu_s": time.process_time() - START[0],
                          "wall_s": time.perf_counter() - START[1], "python": sys.version.split()[0],
                          "mass_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
                          "checker_sha256": sha256(Path(c.__file__).read_bytes()).hexdigest()}),
              file=sys.stderr)
