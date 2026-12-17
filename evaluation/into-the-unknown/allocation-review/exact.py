"""Exact certificate checks for g=3, sigma=11/5 and 1+epsilon=9/8.

Gaussian integers are (real, imaginary) pairs.  Only the common-contrast
bracket's initial guess is floating point.  Every accepted endpoint and gap
inequality is subsequently checked with integers or fractions.
"""
from fractions import Fraction as F

G = 3
N = 1 << 40  # rational grid for t
Q = 10**14   # outward rounding of reported fractions before aggregation
SHIFT = 69


def require(ok, message):
    if not ok:
        raise ValueError(message)


def dyadics(matrix):
    """Return Gaussian integer rows A and q with input exactly A/q."""
    cells = [(float(z.real).as_integer_ratio(), float(z.imag).as_integer_ratio())
             for z in matrix.flat]
    q = max(max(a, b) for (_, a), (_, b) in cells)
    vals = [(x * (q // a), y * (q // b)) for (x, a), (y, b) in cells]
    d = matrix.shape[1]
    return [vals[i:i+d] for i in range(0, len(vals), d)], q


def product_col(X, i, j):
    # row i times the conjugate transpose of row j
    r = s = 0
    for (x, y), (u, v) in zip(X[i], X[j]):
        r += x*u + y*v
        s += y*u - x*v
    return r, s


def from_rows(X):
    B, q = dyadics(X)
    return [[product_col(B, i, j) for j in range(3)] for i in range(3)], q*q


def shifted(A, q, bits):
    # Apply a shift in rational arithmetic. Never cast it back to binary64.
    p = max(q, 1 << bits)
    return [[(r*(p//q) + (p >> bits)*(i == j), v*(p//q))
             for j, (r, v) in enumerate(row)] for i, row in enumerate(A)], p


def principal(matrix):
    """PSD, determinant and rank by fraction-free Hermitian elimination.

    At a zero pivot PSD requires a zero active row. Drop it without division.
    For an indefinite matrix return no determinant or rank.
    """
    M = [r.copy() for r in matrix]
    n, prev, rank = len(M), 1, 0
    for k in range(n):
        a, im = M[k][k]
        if im or a < 0:
            return False, None, None
        if a == 0:
            if any(z != (0, 0) for z in M[k][k+1:]):
                return False, None, None
            continue
        rank += 1
        for i in range(k+1, n):
            x, y = M[k][i]
            for j in range(i, n):
                u, v = M[k][j]
                r, t = M[i][j]
                re, rem = divmod(a*r - x*u - y*v, prev)
                im, rem2 = divmod(a*t - x*v + y*u, prev)
                if rem or rem2:
                    raise ArithmeticError("inexact Bareiss division")
                M[i][j] = re, im
        prev = a
    return True, (prev if rank == n else 0), rank


def terms(A, q):
    # S_i = A[:,i] A[i,:], and base = 11 q A.
    def entry(j, k, i):
        x, y = A[j][i]
        u, v = A[i][k]
        return x*u - y*v, y*u + x*v
    S = [[[entry(j, k, i) for k in range(3)] for j in range(3)]
         for i in range(3)]
    base = [[(11*q*x, 11*q*y) for x, y in row] for row in A]
    return base, S


def combination(base, S, p, c):
    return [[tuple(p*base[j][k][h] + 5*sum(c[i]*S[i][j][k][h] for i in range(3))
                   for h in (0, 1)) for k in range(3)] for j in range(3)]


def matrices(base, S, counts, p):
    # W=counts/p. M[b]=5 q^2 p (sigma G + G diag(W[b]) G).
    # D=405 q^2 p times the congruence of the affine test in Gram coordinates.
    M = [combination(base, S, p, row) for row in counts]
    B = combination(base, S, 3*p, [p]*3)
    K = [[(-8*x, -8*y) for x, y in row] for row in B]
    D = [row*3 for row in K]*3
    D = [row.copy() for row in D]
    for b, block in enumerate(M):
        for j, row in enumerate(block):
            for k, (x, y) in enumerate(row):
                u, v = K[j][k]
                D[3*b+j][3*b+k] = 81*x+u, 81*y+v
    return D, M


def symmetric(base, S, numerator, denominator):
    counts = [[denominator - numerator + 3*numerator*(b == i)
               for i in range(3)] for b in range(3)]
    return principal(matrices(base, S, counts, 3*denominator)[0])[0]


def rational_mass(W):
    # Normalize each dyadic column by its exact sum.
    A, _ = dyadics(W)
    sums = [sum(row[i][0] for row in A) for i in range(3)]
    p = sums[0]*sums[1]*sums[2]
    C = [[r*(p//sums[i]) for i, (r, _) in enumerate(row)] for row in A]
    require(p > 0 and all(x >= 0 for row in C for x in row), "bad rational mass")
    return C, p


def dlogdet(M, det, S, offset, factor):
    # det(M+uu*)/det(M)-1 = u* inv(M) u. The term S equals uu*.
    V = [row.copy() for row in M]
    for i in range(3):
        for j in range(i, 3):
            a, b = V[offset+i][offset+j]
            x, y = S[i][j]
            V[offset+i][offset+j] = a+x, b+y
    ok, new, _ = principal(V)
    require(ok and new >= det > 0, "rank-one determinant test")
    return F((new-det)*factor, det)


def dual_intervals(base, S, W, mu):
    """Exact full dual and dual with the diagonal inverse removed."""
    C, p = rational_mass(W)
    D, local = matrices(base, S, C, p)
    ok, det, _ = principal(D)
    require(ok and det > 0, "exact directed feasibility")
    mass = [[F(x, p) for x in row] for row in C]
    ell = 1 - sum(mass[i][i] for i in range(3))/3
    mu = F(float(mu))
    require(mu > 0, "positive cone multiplier")
    full, lift = [], []
    trace = F(9)
    for b in range(3):
        ok, db, _ = principal(local[b])
        require(ok and db > 0, "singular local block")
        full.append([])
        lift.append([])
        for i in range(3):
            a = dlogdet(D, det, S[i], 3*b, 405*p)
            z = dlogdet(local[b], db, S[i], 0, 5*p)
            require(a >= z, "inverse order")
            full[b].append(mu*a)
            lift[b].append(mu*(a-z))
            trace += (F(1, 3)-mass[b][i])*z

    def gap(scores, cone, optimize=False):
        # For alpha>=0 each column compares the diagonal and the best other row.
        diagonal = [scores[i][i] for i in range(3)]
        gain = [max(scores[b][i] for b in range(3) if b != i) - diagonal[i]
                for i in range(3)]
        slope = cone + sum(diagonal) - sum(mass[b][i]*scores[b][i]
                                          for b in range(3) for i in range(3))
        candidates = [F(1)]
        if optimize:
            candidates.extend([F(0)] + [1/d for d in gain if d > 0])
        return min(ell + (a*slope + sum(max(0, a*d - 1) for d in gain))/3
                   for a in candidates)

    old = gap(full, 9*mu)
    cone = mu*F(8, 27)*trace
    reduced = gap(lift, cone)
    best = gap(lift, cone, True)
    require(0 <= best <= reduced < old <= F(1, 100000), "exact width/order")
    # h_+ = (19+sqrt(73))/18 < 31/20.  A rational weaker guarantee.
    require(old - reduced >= mu*(F(60, 31) - 1), "uniform improvement")
    return ell, old, reduced, best


def grid_bracket(base, S, t):
    anchor = int(float(t)*N)
    lo, hi = max(0, anchor-1), min(N, anchor+2)
    require(lo < hi and symmetric(base, S, lo, N) and
            not symmetric(base, S, hi, N), "common bracket")
    return F(2*(N-hi), 3*N), F(2*(N-lo), 3*N)


def exact(grams, mass, mu, t, sources=None):
    """Use either the retained Gram bytes or exact dyadic source products."""
    sizes, rank = {}, [0]*4
    sums = {k:0 for k in ("loss_lower", "loss_upper", "common_lower", "common_upper")}
    peak = [F(0)]*3
    first = None
    min_win = F(1)
    max_bad_trace = F(0)
    shifted_failures = easy = exact_wins = 0
    for n, gram in enumerate(grams):
        A, q = dyadics(gram) if sources is None else from_rows(sources[n])
        ok, _, r = principal(A)
        if not ok:
            require(sources is None and mu[n] == 0, "indefinite Gram or active repair")
            sizes[n//544] = sizes.get(n//544, 0) + 1
            if first is None:
                first = list((n//544, n//17 % 32, n % 17))
            max_bad_trace = max(max_bad_trace, F(sum(A[i][i][0] for i in range(3)), q))
            shifted_failures += int(not principal(shifted(A, q, SHIFT+1)[0])[0])
            A, q = shifted(A, q, SHIFT)
            require(principal(A)[0], "failed PSD repair")
        else:
            rank[r] += 1
        # T <= I + X*X/(g sigma). The trace test needs no determinant.
        if 40*sum(A[i][i][0] for i in range(3)) <= 33*q:
            require(mu[n] == 0, "inexact dispatch")
            easy += 1
            continue
        base, S = terms(A, q)
        require(symmetric(base, S, 1, 1) == (mu[n] == 0), "exact identity")
        if mu[n] == 0:
            continue
        require(r == G, "rank deficiency in positive dispatch")
        ell, old, reduced, best = dual_intervals(base, S, mass[n], mu[n])
        cl, cu = grid_bracket(base, S, t[n])
        require(cl > ell, "common contrast comparison")
        min_win = min(min_win, cl - ell)
        exact_wins += 1
        for i, value in enumerate((old, reduced, best)):
            peak[i] = max(peak[i], value)
        for name, value in zip(sums, (ell-best, ell, cl, cu)):
            sums[name] += (value*Q).__floor__() if name.endswith("lower") else (value*Q).__ceil__()

    # Integer endpoints and their common denominator are authoritative.
    return dict(input="stored_gram" if sources is None else "exact_source_products",
                unshifted_psd_ranks=rank, indefinite_by_block=sizes, first_indefinite=first,
                max_bad_trace=float(max_bad_trace), repair_power_of_two=-SHIFT if sizes else None,
                still_indefinite_one_smaller_shift=shifted_failures, trace_only=easy,
                identity=len(grams)-exact_wins, strict_common_wins=exact_wins,
                min_win_floor=(min_win*Q).__floor__()/Q, grid_denominator=N,
                gap_ceiling_1e14=[(v*Q).__ceil__() for v in peak],
                outward_mean_numerators=sums, mean_denominator=len(grams)*Q,
                approximate_means={k:v/(len(grams)*Q) for k, v in sums.items()})
