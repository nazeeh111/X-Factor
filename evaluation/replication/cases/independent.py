"""Second solutions from packet data alone. No grader or primary solver imports."""
import json
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def source(task, stage):
    first = (ROOT / f"{task}.1.txt").read_text(encoding="utf8").splitlines()
    d = json.loads(first[first.index("Data")+1])
    if stage == 2:
        lines = (ROOT / f"{task}.2.txt").read_text(encoding="utf8").splitlines()
        change = json.loads(next(x for x in lines if x.startswith("{")))
        if task == "R01":
            d["C"].append(change["add"])
        elif task == "R02":
            d["nulls"][-1] = change["replace"]
        elif task == "R03":
            d["lane"] = change["lane"]
    return d


def components(nodes, selected):
    groups = [{u} for u in nodes]
    for u, v in selected:
        a, b = [next(g for g in groups if x in g) for x in (u, v)]
        if a is not b:
            groups.remove(b)
            a.update(b)
    return groups


def forests(d):
    """All spanning trees and all two-component forests, edge copies distinct."""
    n = d["vertices"]
    blocks = []
    volume = 1
    for name in ("A", "B", "C"):
        edges = d[name]
        nodes = sorted({u for edge in edges for u in edge})
        trees = sum(len(components(nodes, e)) == 1 for e in combinations(edges, len(nodes)-1))
        volume *= trees
        counts = defaultdict(int)
        for subset in combinations(edges, len(nodes)-2):
            groups = components(nodes, subset)
            if len(groups) == 2:
                other = next(g for g in groups if 0 not in g)
                for u in other:
                    for v in other:
                        counts[u, v] += 1
        blocks.append((trees, counts))
    scaled = [[0] * n for _ in range(n)]
    for count, transfer in blocks:
        for (u, v), num in transfer.items():
            scaled[u][v] = num * (volume // count)
    # Check the forest identity directly, without relying on its derivation.
    for i in range(1, n):
        for j in range(1, n):
            total = 0
            for u, v in d["A"] + d["B"] + d["C"]:
                total += ((i == u) - (i == v)) * (scaled[u][j] - scaled[v][j])
            assert total == volume * (i == j)
    divisors = [k for k in range(1, volume+1) if volume % k == 0]
    orders = {}
    for u, v in combinations(range(n), 2):
        diff = [x-y for x, y in zip(scaled[u], scaled[v])]
        orders[u, v] = next(k for k in divisors if all((k*z) % volume == 0 for z in diff))
    peak = max(orders.values())
    pair = min(p for p, k in orders.items() if k == peak)
    u, v = pair
    fire = [(x-y)*peak//volume for x, y in zip(scaled[u][1:], scaled[v][1:])]
    values = list(orders.values())
    answer = dict(local=orders[tuple(d["local"])], probe=orders[tuple(d["probe"])],
                  volume=volume, exponent=next(k for k in divisors if all(k % x == 0 for x in values)),
                  peak=peak, ties=values.count(peak),
                  spectrum=[[x, values.count(x)] for x in sorted(set(values))],
                  pair=list(pair), period=peak, fire=fire, modulus=peak,
                  potential=[-z for z in fire])
    return dict(answer=answer, orders=[[u, v, k] for (u, v), k in orders.items()])


def arrangement(d):
    """Enumerate intersections in (E,P), group surviving vertices by cell."""
    e0, e1 = d["epoch"]
    b0, b1 = d["second"]
    p0, p1 = d["period"]
    observed, cells = [], {}
    for n in range(1, 1+(b1-e0)//p0):
        if e1 + n*p1 < b0:
            continue
        observed.append(n)
        lines = [(1, 0, e0), (1, 0, e1), (0, 1, p0), (0, 1, p1),
                 (1, n, b0), (1, n, b1)]
        relevant = []
        for j in range(1, n):
            for a, b in d["nulls"]:
                if n*a < (n-j)*e1 + j*b1 and n*b > (n-j)*e0 + j*b0:
                    relevant.append((j, a, b))
                    lines.extend([(1, j, a), (1, j, b)])
        groups = defaultdict(set)
        for (a, b, c), (u, v, w) in combinations(lines, 2):
            den = a*v-b*u
            if den == 0:
                continue
            e, p = Q(c*v-b*w, den), Q(a*w-c*u, den)
            if not (e0 <= e <= e1 and p0 <= p <= p1 and b0 <= e+n*p <= b1):
                continue
            if any(x < e+j*p < y for j, x, y in relevant):
                continue
            pattern = tuple(e+j*p <= x for j, x, y in relevant)
            groups[pattern].add((e, p))
        if groups:
            cells[n] = list(groups.values())

    def integer(x):
        if x != int(x):
            raise ArithmeticError("nonintegral requested answer")
        return int(x)

    def all_vertices(n):
        return set().union(*cells[n])

    c, n, j = d["control"], d["target"], d["future_index"]
    ctrl = min(c*(e+(c+1)*p) for e, p in all_vertices(c))
    pp = [n*p for e, p in all_vertices(n)]
    times = [(2*(e+j*p), e, e+n*p) for e, p in all_vertices(n)]
    hulls = []
    for vertices in cells[n]:
        projected = [2*(e+j*p) for e, p in vertices]
        hulls.append((min(projected), max(projected)))
    forecast = []
    for lo, hi in sorted(hulls):
        if forecast and forecast[-1][1] >= lo:
            forecast[-1][1] = max(forecast[-1][1], integer(hi))
        else:
            forecast.append([integer(lo), integer(hi)])
    possible, guaranteed = [], []
    f0, f1 = d["campaign"]
    for alias, pieces in cells.items():
        # A period varies very little within one alias. A bound from the
        # positive detections alone determines which indices can hit the visit.
        js = [k for k in range(alias+1, 1+(f1-e0)//p0)
              if e0 + k*Q(b0-e1, alias) <= f1 and e1 + k*Q(b1-e0, alias) >= f0]
        assert len(js) <= 1
        if js:
            k = js[0]
            ranges = [(min(e+k*p for e, p in vs), max(e+k*p for e, p in vs)) for vs in pieces]
            if any(lo <= f1 and hi >= f0 for lo, hi in ranges):
                possible.append(alias)
            if all(f0 <= lo and hi <= f1 for lo, hi in ranges):
                guaranteed.append(alias)
    answer = dict(span=[min(observed), max(observed)], survive=sorted(cells), control=integer(ctrl),
                  period=[integer(min(pp)), integer(max(pp))], forecast=forecast,
                  first=[integer(z) for z in min(times)[1:]],
                  last=[integer(z) for z in max(times)[1:]],
                  possible=possible, guaranteed=guaranteed)
    return dict(answer=answer)


# Polynomials are in ascending powers with [] denoting zero.
def clean(p):
    p = list(p)
    while p and not p[-1]:
        p.pop()
    return p


def quotient(a, b):
    r = clean(a)
    q = [0] * max(0, len(r)-len(b)+1)
    while len(r) >= len(b):
        i = len(r)-len(b)
        q[i] = Q(r[-1], b[-1])
        for j, v in enumerate(b):
            r[i+j] -= v*q[i]
        r = clean(r)
    return q, r


def polynomial_gcd(a, b):
    while b:
        a, b = b, quotient(a, b)[1]
    return [Q(v, a[-1]) for v in a]


def divide(a, b):
    q, r = quotient(a, b)
    assert not r
    return q


def slope(p):
    return [i*p[i] for i in range(1, len(p))]


def value(p, x):
    y = 0
    for c in reversed(p):
        y = y*x + c
    return y


def interior_root(p, a, b):
    """Sturm count for a square-free factor, ignoring band endpoints."""
    for x in (a, b):
        if value(p, x) == 0:
            p = divide(p, [-x, 1])
    if len(p) < 2:
        return False
    seq = [p, slope(p)]
    while len(seq[-1]) > 1:
        remainder = quotient(seq[-2], seq[-1])[1]
        assert remainder
        seq.append([-c for c in remainder])

    def changes(x):
        signs = [z > 0 for z in (value(t, x) for t in seq) if z]
        return sum(u != v for u, v in zip(signs, signs[1:]))
    return changes(a) > changes(b)


def nonnegative(p, a, b):
    """A nonzero polynomial is nonnegative iff an interior sample is positive
    and no root of odd multiplicity is strictly inside the interval."""
    p = clean(p)
    if not p:
        return True
    if value(p, a) < 0 or value(p, b) < 0:
        return False
    samples = (value(p, a + (b-a)*Q(i, len(p)+1)) for i in range(1, len(p)+1))
    if next(z for z in samples if z) < 0:
        return False
    g = polynomial_gcd(p, slope(p))
    remaining = divide(p, g)
    power = 1
    while len(remaining) > 1:
        shared = polynomial_gcd(remaining, g)
        if power % 2 == 1 and interior_root(divide(remaining, shared), a, b):
            return False
        g = divide(g, shared)
        remaining = shared
        power += 1
    return True


def response(h, lane, delta, dc):
    taps = list(h)
    if lane:
        taps[lane] += delta
        taps[0] -= 2*delta
    return [[taps[0] - target - 2*taps[2] + 2*taps[4],
             2*taps[1] - 6*taps[3], 4*taps[2] - 16*taps[4],
             8*taps[3], 16*taps[4]] for target in (0, dc)]


def certify(h, lane, d):
    """Find the least passing integer tier via exact polynomial sign tests."""
    restrictions = []
    lo = 0
    for sign in ((-1, 1) if lane else (0,)):
        for p, (a, b) in zip(response(h, lane, sign, d["dc"]), d["band_q"]):
            a, b = Q(a, 1000), Q(b, 1000)
            restrictions.append((p, a, b))
            # A direct sample is only a lower bound on the continuum error.
            e = max(abs(value(p, a + (b-a)*Q(i, 64))) for i in range(65))
            lo = max(lo, int(-(-1000*e // 1)))

    def good(tier):
        for p, a, b in restrictions:
            for sign in (1000, -1000):
                test = [sign*c for c in p]
                test[0] += tier
                if not nonnegative(test, a, b):
                    return False
        return True

    hi = lo
    while not good(hi):
        hi = hi*2 + 1
    while lo < hi:
        mid = (lo+hi)//2
        if good(mid):
            hi = mid
        else:
            lo = mid+1
    return lo


def alternate_candidates(d, lane, cap):
    """Enumerate center and first three sides. Compute the last side by DC."""
    lo, hi = d["side"]
    size = 16
    use = [(-16, 0), (-4, 0), (12, d["dc"]), (-8, 0)]
    for a, b in d["band_q"]:
        for i in range(a*size//1000, b*size//1000 + 1):
            use.append((i, d["dc"] if i > 0 else 0))
    rows = []
    for q, target in use:
        cosines = [size**4, q*size**3]
        while len(cosines) < 5:
            cosines.append(2*q*cosines[-1]//size-cosines[-2])
        for delta in ((1, -1) if lane else (0,)):
            bias = -target*size**4 + 2*delta*(cosines[lane]-size**4)
            rows.append((bias, *(2*v for v in cosines[1:])))
    best = []
    for h in range(d["center"][0], d["center"][1]+1):
        if (d["dc"]-h) % 2:
            continue
        total = (d["dc"]-h)//2
        center = h*size**4
        for a, b, c in product(range(lo, hi+1), repeat=3):
            e = total - a-b-c
            if not lo <= e <= hi:
                continue
            for fixed, A, B, C, E in rows:
                if 1000*abs(center + fixed + A*a + B*b + C*c + E*e) > cap*size**4:
                    break
            else:
                candidate = [h, a, b, c, e]
                exact = certify(candidate, lane, d)
                if exact <= cap:
                    best.append([exact, candidate])
    return sorted(best)


def filters(d):
    lane = d["lane"]
    candidates = alternate_candidates(d, lane, d["candidate_threshold"])
    nominal = alternate_candidates(d, 0, 2800)
    m, taps = candidates[0]
    stock = d["stock"]
    x = Q(d["point_q"], 1000)
    point = max(abs(value(response(stock, lane, sign, d["dc"])[0], x)) for sign in (-1, 1))
    peaks = [(abs(value(p, Q(q, 1000))), q, sign)
             for sign in (-1, 1)
             for p, (a, b) in zip(response(taps, lane, sign, d["dc"]), d["band_q"])
             for q in range(a, b+1)]
    _, q, sign = max(peaks)
    answer = dict(point=int(-(-1000*point//1)), stock=certify(stock, lane, d),
                  nominal=nominal[0][0], count=sum(v <= d["count_threshold"] for v, h in candidates),
                  taps=taps, tier=m, stress=[q, sign], lower=m,
                  probes=sorted(set([-1000, -900, -800, -700, -600, -500, -400,
                                     -300, -250, 750, 850, q])))
    return dict(answer=answer, candidates=candidates)


def solve():
    return {task: [fn(source(task, stage)) for stage in (1, 2)]
            for task, fn in [("R01", forests), ("R02", arrangement), ("R03", filters)]}


if __name__ == "__main__":
    print(json.dumps(solve(), indent=2))
