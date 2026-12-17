"""Primary exact solutions. This is a custodian-only file until retirement."""
import json
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb, gcd, lcm
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "inputs.json").read_text(encoding="utf8"))


def graph(d, stage):
    """Rational Gauss-Jordan inversion of the reduced Laplacian."""
    n = d["vertices"] - 1
    m = [[Q(0)] * n + [Q(r == c) for c in range(n)] for r in range(n)]
    edges = d["A"] + d["B"] + d["C"] + [d["add"]] * (stage - 1)
    for u, v in edges:
        for i, j in ((u, v), (v, u)):
            if i:
                m[i-1][i-1] += 1
                if j:
                    m[i-1][j-1] -= 1
    det = 1
    for r in range(n):
        # Positive definiteness means all leading principal minors are nonzero.
        p = m[r][r]
        det *= p
        m[r] = [x / p for x in m[r]]
        for j in range(n):
            if j != r:
                m[j] = [a - m[j][r] * b for a, b in zip(m[j], m[r])]
    assert det.denominator == 1
    rows = [[Q(0)] * n] + [r[n:] for r in m]
    cols = {(u, v): [x-y for x, y in zip(rows[u], rows[v])]
            for u, v in combinations(range(n+1), 2)}
    orders = {p: lcm(*(x.denominator for x in col)) for p, col in cols.items()}
    peak = max(orders.values())
    u, v = next(pair for pair in orders if orders[pair] == peak)
    firing = [int(peak * x) for x in cols[u, v]]
    # This instance permits a self-dual certificate for this pair.
    assert gcd(([0] + firing)[u] - ([0] + firing)[v], peak) == 1
    counts = Counter(orders.values())
    answer = dict(local=orders[tuple(d["local"])], probe=orders[tuple(d["probe"])],
                  volume=int(det), exponent=lcm(*orders.values()),
                  peak=peak, ties=counts[peak],
                  spectrum=[list(item) for item in sorted(counts.items())],
                  pair=[u, v], period=peak, fire=firing,
                  modulus=peak, potential=[x % peak for x in firing])
    return dict(answer=answer, orders=[[a, b, k] for (a, b), k in orders.items()])


def clip(vertices, a, b, limit):
    """Intersect a closed polygon with a*x + b*y <= limit, retaining faces."""
    out = []
    if not vertices:
        return out
    for p, q in zip(vertices, vertices[1:] + vertices[:1]):
        r = a * p[0] + b * p[1] - limit
        s = a * q[0] + b * q[1] - limit
        if r <= 0:
            out.append(p)
        if (r < 0 < s) or (s < 0 < r):
            out.append(tuple(x + r * (y-x) / (r-s) for x, y in zip(p, q)))
    return out


def union(intervals):
    result = []
    for a, b in sorted(intervals):
        if result and a <= result[-1][1]:
            result[-1][1] = max(b, result[-1][1])
        else:
            result.append([a, b])
    return result


def exact(x):
    assert x.denominator == 1, x
    return int(x)


def transits(d, stage):
    """Use the two observed epochs as coordinates and split at each null."""
    l, r = map(Q, d["epoch"])
    a, b = map(Q, d["second"])
    p, q = d["period"]
    nulls = d["nulls"][:-1] + [d["nulls"][-1] if stage == 1 else d["replace"]]
    n0, n1 = int(-((r-a) // q)), int((b-l) // p)
    live = {}
    for n in range(n0, n1 + 1):
        poly = [(l, a), (r, a), (r, b), (l, b)]
        poly = clip(clip(poly, 1, -1, -n*p), -1, 1, n*q)
        pieces = [poly] if poly else []
        for j in range(1, n):
            # All windows lie strictly between the two measured transits.
            for x, y in nulls:
                if (n-j)*r + j*b <= n*x or (n-j)*l + j*a >= n*y:
                    continue
                split = []
                for piece in pieces:
                    split += [clip(piece, n-j, j, n*x), clip(piece, j-n, -j, -n*y)]
                pieces = [part for part in split if part]
        if pieces:
            live[n] = pieces
    control = d["control"]
    next_time = min((control+1)*y - x for poly in live[control] for x, y in poly)
    t = d["target"]
    j = d["future_index"]
    future = lambda x, y: 2 * ((t-j)*x + j*y) / t
    projected = []
    witnesses = []
    for poly in live[t]:
        here = [(future(x, y), x, y) for x, y in poly]
        projected.append((min(here)[0], max(here)[0]))
        witnesses.extend(here)
    periods = [y-x for poly in live[t] for x, y in poly]
    low, high = d["campaign"]
    assert high-low < p
    possible, guaranteed = [], []
    for n, pieces in live.items():
        some = False
        every = True
        for poly in pieces:
            covered = False
            for index in range(n+1, int((high-l)//p) + 1):
                times = [((n-index)*x + index*y) / n for x, y in poly]
                if min(times) <= high and max(times) >= low:
                    some = True
                if low <= min(times) and max(times) <= high:
                    covered = True
            # At a point at most one index can meet the campaign window.
            # Disjoint closed sets cannot split a connected polygon covering it.
            every = every and covered
        if some:
            possible.append(n)
        if every:
            guaranteed.append(n)
    answer = dict(span=[n0, n1], survive=list(live), control=exact(next_time),
                  period=[exact(min(periods)), exact(max(periods))],
                  forecast=[[exact(lo), exact(hi)] for lo, hi in union(projected)],
                  first=[exact(z) for z in min(witnesses)[1:]],
                  last=[exact(z) for z in max(witnesses)[1:]],
                  possible=possible, guaranteed=guaranteed)
    return dict(answer=answer)


def terms(q):
    """Scale the DC-constrained residual by 1000**4 at x=q/1000."""
    n, c = 1000, q*q
    return (32 * n**4 if q < 0 else 0,
            2*(q-n)*n**3, 4*(c-n*n)*n*n,
            8*c*q*n-6*q*n**3-2*n**4, 16*c*c-16*c*n*n)


def grid_peak(h, lane, grid):
    def evaluate(q, r):
        v = r[0] + sum(x*y for x, y in zip(h[1:], r[1:]))
        change = r[lane] if lane else 0
        return abs(v) + abs(change), q, 1 if v*change > 0 else -1
    value, q, sign = max(evaluate(q, r) for q, r in grid)
    return -(-value // 10**9), q, sign


def bernstein_nonnegative(poly, left, right, depth=0):
    """Exact Bernstein form of P(left + (right-left)*t) on [0,1]."""
    a = [sum(poly[j] * comb(j, i) * left**(j-i) * (right-left)**i
             for j in range(i, 5)) for i in range(5)]
    b = [sum(a[i] * Q(comb(k, i), comb(4, i)) for i in range(k+1))
         for k in range(5)]
    if min(b) >= 0:
        return True
    if b[0] < 0 or b[4] < 0:
        return False
    if depth > 32:
        raise ArithmeticError("inconclusive Bernstein certificate")
    mid = (left+right)/2
    return (bernstein_nonnegative(poly, left, mid, depth+1)
            and bernstein_nonnegative(poly, mid, right, depth+1))


def confirm_peak(design, lane, tier, d):
    for delta in ((-1, 1) if lane else (0,)):
        h = list(design)
        h[lane] += delta
        h[0] -= 2*delta
        for lo, hi in d["band_q"]:
            a, b, c, e, f = h
            target = 0 if lo < 0 else d["dc"]
            p = [a - 2*c + 2*f - target, 2*b-6*e, 4*c-16*f, 8*e, 16*f]
            for sign in (-1, 1):
                upper = [sign*1000*x for x in p]
                upper[0] += tier
                assert bernstein_nonnegative(upper, Q(lo, 1000), Q(hi, 1000)), (h, tier)


def filters(d, stage):
    """Exact finite lower envelopes, then continuum upper certificates."""
    lane = d["lane"][stage-1]
    coarse = [-1000, -250, 750, -500, -875, -625, -750, -375, 875]
    grid = [(q, terms(q)) for lo, hi in d["band_q"] for q in range(lo, hi+1)]
    side = range(d["side"][0], d["side"][1]+1)
    center = range(d["center"][0], d["center"][1]+1)
    kept = {}
    for k, limit in [(0, 2600), (lane, d["candidate_threshold"])]:
        candidates = []
        small = [(r[0], *r[1:], abs(r[k]) if k else 0) for r in map(terms, coarse)]
        for a, b, c, e in product(side, repeat=4):
            h = d["dc"] - 2*(a+b+c+e)
            if h not in center:
                continue
            for z, A, B, C, E, change in small:
                if abs(z+a*A+b*B+c*C+e*E) + change > limit*10**9:
                    break
            else:
                taps = [h, a, b, c, e]
                value, q, sign = grid_peak(taps, k, grid)
                if value <= limit:
                    confirm_peak(taps, k, value, d)
                    candidates.append((value, taps, q, sign))
        assert candidates
        kept[k] = sorted(candidates)
    best, taps, q, sign = kept[lane][0]
    probes = sorted(set(coarse + [q]))
    assert len(probes) <= d["probe_limit"]
    # A separate direct enumeration of this particular lower certificate
    # appears in the submission verifier and is exercised by the controls.
    stock, *_ = grid_peak(d["stock"], lane, grid)
    confirm_peak(d["stock"], lane, stock, d)
    x = d["point_q"]
    point, *_ = grid_peak(d["stock"], lane, [(x, terms(x))])
    answer = dict(point=point, stock=stock, nominal=kept[0][0][0],
                  count=sum(v <= d["count_threshold"] for v, *_ in kept[lane]),
                  taps=taps, tier=best, stress=[q, sign], lower=best, probes=probes)
    return dict(answer=answer, candidates=[[v, h] for v, h, *_ in kept[lane]])


def solve():
    return {task: [fn(DATA[task], i) for i in (1, 2)]
            for task, fn in [("R01", graph), ("R02", transits), ("R03", filters)]}


if __name__ == "__main__":
    print(json.dumps(solve(), indent=2))
