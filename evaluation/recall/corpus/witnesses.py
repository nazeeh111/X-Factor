"""Small independent arithmetic checks on the pinned extracts, without task solvers."""
from fractions import Fraction as F
from math import ceil, floor, lcm, prod
from itertools import pairwise

from corpus import PEERS
from sources import read_inputs


def require(condition, label):
    if not condition:
        raise AssertionError(label)


def reduced(edges, pair=None):
    vertices = sorted({x for e in edges for x in e} - {0})
    matrix = []
    for i in vertices:
        row = [sum(((x == i)-(y == i))*((x == j)-(y == j)) for x, y in edges)
               for j in vertices]
        row.append(0 if pair is None else (pair[0] == i)-(pair[1] == i))
        matrix.append(list(map(F, row)))
    det = F(1)
    for i in range(len(vertices)):
        p = matrix[i][i]
        det *= p
        matrix[i] = [z/p for z in matrix[i]]
        for j in range(len(vertices)):
            if j != i:
                matrix[j] = [u-matrix[j][i]*v for u, v in zip(matrix[j], matrix[i])]
    solution = [line[-1] for line in matrix]
    return det, solution, lcm(*(z.denominator for z in solution))


def network(data, check):
    original, change = data["R01.1"], data["R01.2"]
    a, b, c = [original[k] for k in "ABC"]
    fresh = c + [change["add"]]
    old = a + b + c
    full = a + b + fresh
    blocks = [reduced(x)[0] for x in (a, b, fresh)]
    require(blocks == [11, 12, 96] and reduced(full)[0] == prod(blocks) == 12672, "det")
    check("vol", blocks)
    require(sum(blocks) == 119 != prod(blocks), "sum")
    check("badvol", [*blocks, sum(blocks)])
    require(reduced(c)[0] == 64, "uncorrected C")
    check("basevol", [64])
    probe = original["probe"]
    require([reduced(e, probe)[2] for e in (old, full)] == [4, 6], "probe")
    check("oldprobe", [*probe, 4])
    check("pair", [*probe, 6])
    require(all(reduced(e, [10, 12])[2] == 16 for e in (old, full)), "distant")
    check("far", [10, 12, 16])
    _, x, period = reduced(a, original["local"])
    require(period == 11 and [v*period for v in x] == [1, -7, -4, -1], "local")
    check("local", [*original["local"], period])
    require([3*z for z in reduced(b, [5, 7])[1]] == [F(1, 2), 0, F(-1, 2)], "fractional firing")
    check("short", [5, 7, 3])


def transit(data, check):
    d = data["R02.1"]
    revised = d["nulls"][:-1] + [data["R02.2"]["replace"]]
    span = [ceil(F(d["second"][0]-d["epoch"][1], d["period"][1])),
            floor(F(d["second"][1]-d["epoch"][0], d["period"][0]))]
    require(span == [8, 27], "span")
    check("span", span)
    for key, epoch, second, midpoint in (
        ("boundary", 16, 732746, 366381), ("lower", 8, 732700, 366354),
        ("lost", 0, 732738, 366369), ("inward", 19, 732723, 366371),
        ("stale", 0, 732723, F(732723, 2)), ("forecast", -19, 732700, F(732681, 2)),
    ):
        n = d["target"]
        period = F(second-epoch, n)
        for field, value in (("epoch", epoch), ("second", second), ("period", period)):
            require(d[field][0] <= value <= d[field][1], "input bounds")
        times = [epoch+i*period for i in range(1, n)]
        bad = lambda windows: [t for t in times if any(a < t < b for a, b in windows)]
        require(times[10] == midpoint and n == 22, "transit time")
        require(bad(d["nulls"]) == ([midpoint] if key == "stale" else []), "old nulls")
        require(bad(revised) == ([midpoint] if key in ("lost", "inward", "stale") else []), "new nulls")
        if key == "forecast":
            future = epoch+d["future_index"]*period
            require(d["future_index"] == 33 and future == F(2198119, 2)
                    and d["campaign"][0] <= future <= d["campaign"][1], "campaign")
        check(key, [epoch, second, n])


def filter_points(data, check):
    d = data["R03.1"]
    h = d["stock"]
    require(d["lane"] == 1 and data["R03.2"]["lane"] == 2 and
            h[0]+2*sum(h[1:]) == d["dc"] == 32, "stock")
    # Use the Chebyshev recurrence, independent of the explicit source polynomial.
    def ends(lane, q):
        x = F(q, 1000)
        basis = [1, x]
        for _ in range(3):
            basis.append(2*x*basis[-1]-basis[-2])
        target = d["dc"] if q > 0 else 0
        nominal = h[0] - target + 2*sum(u*v for u, v in zip(basis[1:], h[1:]))
        return [1000*(nominal+2*delta*(basis[lane]-1)) for delta in (-1, 1)]
    for key, lane, point, level in (("lane1", 1, -750, 5750), ("lane2", 2, -750, 4000),
                                    ("pass", 2, 750, 2250), ("nyquist", 2, -1000, 0)):
        require(max(map(abs, ends(lane, point))) == level, key)
        check(key, [lane, point, level])
    require(ends(2, 750)[1] == -2250 and ends(1, -1000) == [4000, -4000], "trim sign")
    require(abs(ends(2, -250)[1])-d["candidate_threshold"] == 750, "stopband")
    check("limit", [2, -250, d["candidate_threshold"]])
    require(ends(1, -500) == ends(2, -500) == [2000, -4000], "half")
    check("half", [1, 2, -500, 4000])
    require(ends(1, 1000) == ends(2, 1000) == [0, 0], "gain")
    check("private", [1000, 32])


def optical(data, check):
    d = data["R05"]
    old = d["original"]
    def moments(z):
        return [F(a + b*z, d["divisor"]) for a, b in d["corrected"]]
    q = [20, -12, 1]
    def residual(ms):
        return sum(a*b*ms[i+j] for i, a in enumerate(q) for j, b in enumerate(q))
    require(old == [F(2**j+10**j, 2) for j in range(5)], "old mixture")
    check("mixture", [2, 10])
    require(old[:3] == moments(1)[:3] == moments(-1)[:3] == [1, 6, 52], "moments")
    check("var", [old[1], old[2], old[2]-old[1]**2])
    require(moments(1)[3] > moments(-1)[3] and moments(1)[4] > moments(-1)[4], "common z")
    check("drift", [1, -1])
    values = [residual(moments(z)) for z in (1, -1)]
    require(values == [F(736, 5), F(10912, 65)] and residual(old) == 0 < min(values),
            "affine residual")
    check("gap", [1, 736, 5])
    check("endpoint", [-1, 10912, 65])
    check("optlost", q)


def shop(data, check):
    p = data["profile"]
    c, possible, swaps = [p[k] for k in ("counts_by_swaps", "possible_swaps_by_machine",
                                        "witness_swaps_by_machine")]
    require(c[0] == 1 and sum(c) == 444299227924285440, "histogram")
    check("total", [sum(c)])
    require(len(c) == 61 and c[-1] == 15360, "last distance")
    check("tail", [len(c)-1, c[-1]])
    require(c.count(max(c)) == 1 and max(c) == 40753551227763590, "peak")
    check("mode", [c.index(max(c)), max(c)])
    require(len(swaps) == len(possible) == 15 and sum(map(len, swaps)) == 60 and
            [i for i, s in enumerate(swaps) if not s] == [10], "extreme witness")
    require(all(set(row) <= set(pot) and all(b-a >= 2 for a, b in pairwise(row))
                for row, pot in zip(swaps, possible)), "witness positions")
    check("rows", [sum(map(bool, swaps)), 10])
    check("pool", [sum(map(len, possible))])
    require({2, 3} <= set(possible[0]) and {2, 3} & {3, 4} == {3}, "overlap")
    for key in ("clash", "unsupported"):
        check(key, [0, 2, 3])


def thermal(data, check):
    d = data["inputs"]
    for category, key, value in (("cooling", "cool", "0.1"), ("heating", "heat", "0.01")):
        row = d[category]
        e = list(map(F, row["E"]))
        b = list(map(F, row["B"]))
        margins = [v - max(e[i], e[j]) for v, (i, j) in zip(b, ((0, 1), (0, 2), (1, 2)))]
        require(margins[1] == min(margins) == F(value) and margins.count(min(margins)) == 1, "margin")
        check(key, [category, "13", value])
        if category == "heating":
            require(b[1]-F("0.02") < e[2], "buried")
            check("buried", [category, "13", "0.02"])
            ratio = F(row["bath"])/F(row["cold"])
            check("hratio", [category, ratio.numerator, ratio.denominator])
        else:
            require(b[0] > b[2], "out of order")
            check("order", [category, 12, 23])
            ratio = F(row["hot"])/F(row["bath"])
            check("cratio", [category, ratio.numerator, ratio.denominator])


def audit_arithmetic():
    data = read_inputs()
    remaining = {a.key: a.sample for run in PEERS for a in run.history}
    total = len(remaining)
    require(total == sum(len(r.history) for r in PEERS), "unique ledger keys")
    def check(key, observed):
        require(remaining.pop(key) == observed, f"sample mismatch {key}")
    for method in (network, transit, filter_points, optical, shop, thermal):
        method(data, check)
    require(not remaining, "unexamined witnesses")
    return total
