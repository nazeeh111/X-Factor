"""Independent exact checks on the nine source files. Imports the hash guard only."""
from fractions import Fraction as F
from itertools import permutations
from math import gcd, prod
from probes import raw as data


def det(m):
    p = range(len(m))
    return sum((-1)**sum(s[i] > s[j] for i in p for j in p if i < j)
               * prod(row[k] for row, k in zip(m, s)) for s in permutations(p))


def network(edges, u, v):
    verts = sorted({x for pair in edges for x in pair} - {0})
    m = [[sum(i in pair for pair in edges) if i == j else
          -sum({i, j} == set(pair) for pair in edges) for j in verts] for i in verts]
    d = det(m)
    b = [(i == u) - (i == v) for i in verts]
    n = [det([row[:j] + [rhs] + row[j+1:] for row, rhs in zip(m, b)]) for j in range(len(m))]
    g = gcd(d, *n)
    return d, d // g, [x // g for x in n]


a, b, c = (data["R01.1"][k] for k in "ABC")
new = c + [data["R01.2"]["add"]]
assert network(a, 1, 2) == (11, 11, [1, -7, -4, -1])
assert network(b, 5, 7) == (12, 6, [1, 0, -1])
assert network(c, 8, 9)[:2] == (64, 4)
assert network(new, 8, 9)[:2] == (96, 6)
assert network(c, 10, 12)[1] == network(new, 10, 12)[1] == 16
assert 11 * 12 * 96 == 12672 and 11 + 12 + 96 == 119

d = data["R02.1"]
aliases = [n for n in range(1, 100) if max(d["epoch"][0] + n * d["period"][0], d["second"][0])
           <= min(d["epoch"][1] + n * d["period"][1], d["second"][1])]
assert aliases == list(range(8, 28)) and d["epoch"][0] + 100 * d["period"][0] > d["second"][1]
new = d["nulls"][:-1] + [data["R02.2"]["replace"]]
for e, b, midpoint, prior, post in [(16, 732746, 366381, 0, 0), (8, 732700, 366354, 0, 0),
                                  (0, 732738, 366369, 0, 1), (19, 732723, 366371, 0, 1),
                                  (0, 732723, F(732723, 2), 1, 1), (-19, 732700, F(732681, 2), 0, 0)]:
    assert d["epoch"][0] <= e <= d["epoch"][1] and d["second"][0] <= b <= d["second"][1]
    assert d["period"][0] * 22 <= b - e <= d["period"][1] * 22
    for windows, flag in [(d["nulls"], prior), (new, post)]:
        violations = [j for lo, hi in windows for j in range(23)
                      if 22*lo < (22-j)*e + j*b < 22*hi]
        assert violations == [11] * flag and e + b == 2 * midpoint
assert 2*d["campaign"][0] <= 3*b-e == 2198119 <= 2*d["campaign"][1]

d = data["R03.1"]
assert d["lane"] == 1 and data["R03.2"]["lane"] == 2
for lane, q, absolute in [(1,-750,5750),(2,-750,4000),(2,750,2250),(2,-250,6750),
                          (1,-1000,4000),(2,-1000,0),(1,-500,4000),(2,-500,4000),
                          (1,1000,0),(2,1000,0)]:
    x = F(q, 1000)
    values = []
    for delta in (-1,1):
        h = d["stock"].copy()
        h[0] -= 2 * delta
        h[lane] += delta
        response = h[0]+2*(h[1]*x+h[2]*(2*x**2-1)+h[3]*(4*x**3-3*x)+h[4]*(8*x**4-8*x**2+1))
        values.append(1000*abs(response-(d["dc"] if q > 0 else 0)))
    assert max(values) == absolute
    if q in (-250,750):
        assert values[-1] == absolute
assert 6750 - d["candidate_threshold"] == 750

d = data["R05"]
assert d["original"] == [F(2**j+10**j, 2) for j in range(5)]
# Explicit feasible endpoint measures also certify all intermediate moments by mixing.
for z, x, w, target in [
    (-1, (0,1,3,8,12), ("193/4680","1082/5005","1442/8775","7499/18200","2567/15444"), F(10912,65)),
    (1, (0,1,2,8,12), ("17/640","9/77","329/1200","5557/13440","2973/17600"), F(736,5))]:
    m = [F(a+b*z, d["divisor"]) for a,b in d["corrected"]]
    w = list(map(F,w))
    assert min(w)>0 and all(any(a<=t<=b for a,b in d["bands"]) for t in x)
    assert m == [sum(weight*t**j for t, weight in zip(x,w)) for j in range(5)]
    assert m[:3] == d["original"][:3] and m[2]-m[1]**2 == 16
    assert sum(weight*((t-2)*(t-10))**2 for t,weight in zip(x,w)) == target
assert all(b>0 for a,b in d["corrected"][3:])

p = data["profile"]
hist = dict(enumerate(p["counts_by_swaps"]))
assert hist[0] == 1 and sum(hist.values()) == 444299227924285440
assert max(hist) == 60 and hist[60] == 15360
assert [j for j in hist if hist[j] == max(hist.values())] == [33] and hist[33] == 40753551227763590
pool = {(i,j) for i,row in enumerate(p["possible_swaps_by_machine"]) for j in row}
chosen = {(i,j) for i,row in enumerate(p["witness_swaps_by_machine"]) for j in row}
assert len(pool) == 81 and {(0,2),(0,3)} <= pool and len(chosen) == 60 and chosen <= pool
assert {i for i,j in chosen} == set(range(15)) - {10} and all((i,j+1) not in chosen for i,j in chosen)

t = data["inputs"]
edges = t["convention"].split("edge order ")[1].rstrip(".").split(",")
for key, expected in [("heating",F(1,100)), ("cooling",F(1,10))]:
    v = t[key]
    barriers = dict(zip(edges, map(F,v["B"])))
    wells = dict(zip("123",map(F,v["E"])))
    margins = sorted((b-wells[i], edge) for edge,b in barriers.items() for i in edge)
    assert margins[0] == (expected,"13") and margins[1][0]>expected
    if key == "heating":
        assert barriers["13"]-F(2,100) < wells["3"] and F(v["bath"])/F(v["cold"]) == F(100,3)
    else:
        assert barriers["12"]>barriers["23"] and F(v["hot"])/F(v["bath"]) == 13
print("Exact arithmetic checks passed in all six domains.")
