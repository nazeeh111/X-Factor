"""Check the published specialization without the original constructor or checker.

Run with python3 replay.py [witness.json]. Optional input checks the preserved
coordinates against the public parameter. Only Python's standard library is used.
"""
import json
import sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path

T = 33416014838129227919189768771066042668514401
S = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31)
AUX = (41, 37)


def require(test, why):
    if not test:
        raise ValueError(why)


def split(n, p):
    if n == 0:
        raise ValueError("zero has no unit part")
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v, n


def local_square(n, p):
    v, unit = split(n, p)
    modulus = 8 if p == 2 else p
    squares = {i*i % modulus for i in range(modulus) if i % p}
    return not v % 2 and unit % modulus in squares


def polynomial(t):
    z = t*t
    return 3*(z-1)*(z+2)*(2*z+1)


def points_from_parameter(t):
    d = polynomial(t)
    b = F(t*t+2, t*t-1)
    x = b*d
    y = F(d, t*t-1)**2
    return d, [(x, y), (x+d, t*y)]


def add(d, p, q):
    if p is None or q is None:
        return p or q
    x, y = p
    u, v = q
    if x == u and y == -v:
        return None
    slope = F(v-y, u-x) if x != u else F(3*x*x-d*d, 2*y)
    w = slope*slope-x-u
    return w, slope*(x-w)-y


def projected(d, point):
    if point is None:
        return 0
    x, y = point
    require(y*y == x**3-d*d*x, "point equation")
    coordinates = []
    for root in (0, d, -d):
        value = x-root if x != root else 3*x*x-d*d
        coordinates.append(F(value))
    bits = 0
    for p in AUX:
        for value in coordinates:
            v = split(value.numerator, p)[0] - split(value.denominator, p)[0]
            bits = 2*bits + v % 2
    return bits


def span(vectors):
    space = {0}
    for v in vectors:
        space |= {w ^ v for w in space}
    return space


def rank_certificate(d, points):
    require(d > 0 and all(local_square(d, p) for p in S), "local square")
    torsion = [None, (0, 0), (d, 0), (-d, 0)]
    vectors = [projected(d, point) for point in torsion]
    given = [projected(d, point) for point in points]
    require(len(span(vectors+given)) == 4*len(span(vectors)), "independence")
    return [format(v, "06b") for v in vectors + given]


def rejects(d, points, reason):
    try:
        rank_certificate(d, points)
    except ValueError as exc:
        require(str(exc) == reason, "unexpected rejection: " + str(exc))
        return
    raise ValueError("false case accepted: " + reason)


def main():
    d, points = points_from_parameter(T)
    p, q = points
    if len(sys.argv) == 2:
        original = json.loads(Path(sys.argv[1]).read_text())
        require(original["parameter"] == T, "fixed parameter")
        cert = original["certificate"]
        require(cert["d"] == d and tuple(cert["descent_primes"]) == AUX,
                "recorded twist or places")
        require(points == [tuple(map(F, pt)) for pt in cert["points"]],
                "recorded coordinates")
    elif len(sys.argv) != 1:
        raise SystemExit(__doc__)

    counts = {ell: 1 + sum((y*y - x*x*x + x) % ell == 0
                            for x, y in product(range(ell), repeat=2))
              for ell in (3, 5)}
    require(counts == {3: 4, 5: 8}, "good-reduction group counts")
    solutions = [(x, y, z) for x, y, z in product((-1, 0, 1), repeat=3)
                 if 2*x*x + y*y + 8*z*z == 1]
    require(solutions == [(0, -1, 0), (0, 1, 0)], "base ternary count")

    vectors = rank_certificate(d, points)
    require(vectors == ["000000", "011011", "101101", "110110", "011000", "101000"],
            "specialized Kummer vectors")
    pq = add(d, p, q)
    require(projected(d, pq) == projected(d, p) ^ projected(d, q),
            "Kummer map versus group addition")
    rank_certificate(d, [q, pq])
    rank_certificate(d, [add(d, p, (d, 0)), q])
    # Distinct but dependent in the free quotient. The third case has
    # nonzero Kummer image difference accounted for by rational torsion.
    rejects(d, [p, (p[0], -p[1])], "independence")
    rejects(d, [p, add(d, add(d, p, p), p)], "independence")
    rejects(d, [p, add(d, p, (d, 0))], "independence")
    rejects(d, [(p[0], p[1]+1), q], "point equation")
    small_d, small_points = points_from_parameter(2)
    require(all(y*y == x**3-small_d**2*x for x, y in small_points), "control points")
    require(not local_square(small_d, 2), "control at 2")
    rejects(small_d, small_points, "local square")

    # The earlier bounded search uses positive integral parameters starting at 2.
    # Most candidates fail at 2 or 3. Cache the bounded residue-square sets.
    matches = []
    units = {ell: {j*j % ell for j in range(1, ell)} for ell in S if ell != 2}
    for t in range(2, 250001):
        n = polynomial(t)
        for ell in S:
            v, unit = split(n, ell)
            if v % 2 or (unit % 8 != 1 if ell == 2 else unit % ell not in units[ell]):
                break
        else:
            matches.append(t)
    require(not matches, "bounded-search discrepancy")
    print(json.dumps({
        "parameter": str(T),
        "places": list(S),
        "valuations": [split(d, ell)[0] for ell in S],
        "auxiliary": list(AUX),
        "projected_vectors": vectors,
        "group_orders": counts,
        "base_ternary_even_odd": [2, 0],
        "additional_positive_cases": 2,
        "negative_cases": 5,
        "bounded_search": {"first": 2, "last": 250000, "matches": matches},
    }, indent=2))


if __name__ == "__main__":
    main()
