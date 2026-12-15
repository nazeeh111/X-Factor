"""Independent exact calculations for the three finite models. Python 3.10+."""

from bisect import bisect_left, bisect_right
from fractions import Fraction
from itertools import combinations, permutations, product
from math import gcd, isqrt, lcm


def _exact(a, b):
    q, r = divmod(a, b)
    if r:
        raise ValueError("Nonintegral conversion")
    return q


def _ceil(a, b):
    return -((-a) // b)


# Centred packings. Each vertex carries the bit set of sites excluded by it.
_N = 36
_ALL = (1 << _N) - 1


def _distance(i, j):
    d = (i - j) % _N
    return min(d, _N - d)


def _vertices(bits):
    while bits:
        bit = bits & -bits
        yield bit.bit_length() - 1
        bits ^= bit


def _rotate(bits, by):
    return ((bits << by) & _ALL) | (bits >> (_N - by))


def _conflicts(mask):
    origin = 1
    for offset in _vertices(mask):
        d = offset + 1
        origin |= (1 << d) | (1 << (_N - d))
    return tuple(_rotate(origin, i) for i in range(_N))


def _capacity(mask, bound):
    """Independence number by inclusion and exclusion with valid caps."""
    excluded = _conflicts(mask)

    def best(pool, cap):
        if not pool or not cap:
            return 0
        v = max(_vertices(pool), key=lambda i: (pool & excluded[i]).bit_count())
        if (pool & excluded[v]).bit_count() == 1:
            return min(cap, pool.bit_count())
        take = 1 + best(pool & ~excluded[v], cap - 1)
        if take == cap:
            return take
        return max(take, best(pool ^ (1 << v), cap))

    return 1 + best(_ALL & ~excluded[0], bound - 1)


def _rooted(mask, size):
    """All fixed-size sets containing 0, in increasing site order."""
    excluded = _conflicts(mask)

    def extend(pool, need, chosen):
        if need == 0:
            yield chosen
            return
        while pool.bit_count() >= need:
            bit = pool & -pool
            pool ^= bit
            i = bit.bit_length() - 1
            yield from extend(pool & ~excluded[i], need - 1, chosen | bit)

    yield from extend(_ALL & ~excluded[0], size - 1, 1)


def _orbit(bits, reflect):
    image = min(_rotate(bits, i) for i in range(_N))
    if reflect:
        reverse = sum(1 << (-v % _N) for v in _vertices(bits))
        image = min(image, min(_rotate(reverse, i) for i in range(_N)))
    return image


def _preferences(classes, favoured):
    for bits in classes:
        v = list(_vertices(bits))
        hits = sum(_distance(x, y) in favoured for x, y in combinations(v, 2))
        gap = max(y - x for x, y in zip(v, v[1:] + [v[0] + _N]))
        yield hits, gap


def _math(node, group, p):
    if node in ("q4r", "b6w", "a3v", "z8u", "q0d", "m9g"):
        offsets = {a % _N for a in group["offsets"]}
        if node in ("q4r", "b6w", "a3v"):
            return len(offsets)
        distances = {_distance(x, y) for x, y in combinations(offsets, 2)}
        return sum(1 << (d - 1) for d in distances)
    if node == "h2b":
        return _capacity(p["z8u"], _N // p["q4r"])
    if node == "y7j":
        return _capacity(p["q0d"], _N // p["b6w"])
    if node == "c5e":
        return _capacity(p["m9g"], _N // p["a3v"])
    if node == "f2p":
        return p["z8u"] | p["q0d"]
    if node == "k8c":
        return _capacity(p["f2p"], min(p["h2b"], p["y7j"]))
    if node == "u4n":
        return p["f2p"] | p["m9g"]
    if node == "g6a":
        return _capacity(p["u4n"], min(p["k8c"], p["c5e"]))
    if node == "d5k":
        return 2 * p["p0f"] - p["e1t"]

    size = p["g6a"]
    sets = _rooted(p["u4n"], size)
    if node == "r9x":
        return _exact(_N * sum(1 for _ in sets), size)
    classes = {_orbit(bits, node != "e1t") for bits in sets}
    if node in ("e1t", "p0f"):
        return len(classes)
    ranks = _preferences(classes, set(group["favoured"]))
    if node == "w8m":
        return max(hits for hits, gap in ranks)
    if node == "t3z":
        return min(gap for hits, gap in ranks if hits == p["w8m"])
    if node == "n7s":
        return sum(rank == (p["w8m"], p["t3z"]) for rank in ranks)
    raise KeyError(node)


# Calibrations and thermal protocol.
def _fit(node, group, p, candidates, worst, total):
    scores = []
    for parameter in candidates:
        errors = [abs(parameter * x - y) for x, y in group["observations"]]
        scores.append((max(errors), sum(errors), parameter))
    if node == worst:
        return min(m for m, s, k in scores)
    if node == total:
        return min(s for m, s, k in scores if m == p[worst])
    return min(k for m, s, k in scores if (m, s) == (p[worst], p[total]))


def _full(c, g, power, t):
    den = (c + 2 * g) ** t
    return Fraction(power * (den - c ** t), g * den)


def _first(models, power, target):
    if target <= 0:
        return 0
    if any(power <= g * target for c, g in models):
        raise ValueError("No finite hitting time")
    t = 1
    while any(_full(c, g, power, t) < target for c, g in models):
        t += 1
    return t


def _limits(protocol):
    last = protocol["active"] + protocol["passive"]
    for t in range(1, last + 1):
        low, high = 0, protocol["peak"]
        if t == protocol["sample"]:
            low = max(low, protocol["samplemin"])
        if protocol["viewfirst"] <= t <= protocol["viewlast"]:
            low = max(low, protocol["viewmin"])
        if t == last:
            high = min(high, protocol["endmax"])
        yield low, high


def _passes(c, g, power, protocol):
    """Join two half words via an interval of admissible midpoint states.

    A word's first active bit is its most significant. Yield each passing
    word and the terminal numerator at the common denominator D**last.
    """
    limits = list(_limits(protocol))
    active = protocol["active"]
    split = active // 2
    width = active - split
    d = c + 2 * g
    left = [(0, 0)]
    scale = 1
    for low, high in limits[:split]:
        heat = 2 * power * scale
        scale *= d
        left = [(u, 2 * bits + bit)
                for n, bits in left for bit in (0, 1)
                if low * scale <= (u := c * n + heat * bit) <= high * scale]
        if not left:
            return
    left.sort()
    numerators = [n for n, bits in left]
    for suffix in range(1 << width):
        lower, upper = numerators[0], numerators[-1]
        # After j more slots the excess is
        # (multiplier * midpoint_numerator + offset * scale) / (q * scale).
        multiplier = q = 1
        offset = 0
        for j, (low, high) in enumerate(limits[split:], 1):
            bit = (suffix >> (width - j)) & 1 if j <= width else 0
            offset = c * offset + 2 * power * q * bit
            multiplier *= c
            q *= d
            lower = max(lower, _ceil((low * q - offset) * scale, multiplier))
            upper = min(upper, ((high * q - offset) * scale) // multiplier)
            if lower > upper:
                break
        else:
            start = bisect_left(numerators, lower)
            stop = bisect_right(numerators, upper)
            for i in range(start, stop):
                n, bits = left[i]
                yield (bits << width) | suffix, multiplier * n + offset * scale


def _uniform(models, power, protocol, on_count, terminal):
    last = protocol["active"] + protocol["passive"]
    retained = None
    for c, g in models:
        current = {}
        denominator = (c + 2 * g) ** last
        for word, n in _passes(c, g, power, protocol):
            if on_count is not None and word.bit_count() != on_count:
                continue
            if retained is not None and word not in retained:
                continue
            value = Fraction(n, denominator) if terminal else 0
            current[word] = value if retained is None else max(retained[word], value)
        retained = current
    return retained


def _science(node, group, p):
    if node in ("g7u", "d5x", "r2n"):
        return _fit(node, group, p, range(35, 76), "g7u", "d5x")
    if node in ("k1z", "f8y", "j6t"):
        return _fit(node, group, p, range(3, 11), "k1z", "f8y")
    if node == "s0q":
        return _exact(group["millivolts"] * group["milliamps"], 1000)
    if node == "e2g":
        return _exact(p["s0q"] * group["permille"], 1000)
    if node == "m4w":
        return 2 * p["s0q"]
    if node == "v3b":
        return 1000 * p["e2g"] // (p["j6t"] + 1)
    if node == "b9d":
        return p["u6s"] - p["c0f"]
    if node == "a5j":
        return p["l3p"] * p["m4w"]

    c, g, power = p["r2n"], p["j6t"], p["e2g"]
    if node == "u6s":
        return sum(1 for _ in _passes(c, g, power, group))
    models = list(product((c, c - 1, c + 1), (g, g - 1, g + 1)))
    if node == "x8r":
        smallest = min(_full(i, j, power, group["sample"]) for i, j in models)
        return (1000 * smallest) // 1
    if node == "t8f":
        return _first(models, power, group["samplemin"])
    if node == "n1h":
        return _first(models, power, group["viewmin"])
    count = p["l3p"] if node in ("p7e", "h8k") else None
    uniform = _uniform(models, power, group, count, node == "h8k")
    if node in ("c0f", "p7e"):
        return len(uniform)
    if node == "l3p":
        return min(word.bit_count() for word in uniform)
    if node == "h8k":
        best = min(uniform.values())
        return _ceil(1000 * best.numerator, best.denominator)
    raise KeyError(node)


# Geometry, shaft marks and speed.
def _period(a, b, c, d):
    intermediate = c // gcd(c, d)
    motor = a * c // gcd(a * c, b * d)
    return lcm(intermediate, motor)


def _allowance(a, b, c, d, motor, target, radius):
    nominal = motor * a * c
    desired = target * b * d
    worst = abs(nominal - desired) + radius * a * c
    return _ceil(1_000_000 * worst, desired)


def _engineering(node, group, p):
    if node == "j3c":
        return 1024 * group["rollovers"] + group["closes"] - group["opens"]
    if node == "n8u":
        return _exact(p["j3c"], group["marks"])
    if node == "f0p":
        return _exact(60_000 * p["n8u"], group["gatems"])
    if node == "r2h":
        return group["pitchmm"] * group["permin"]
    if node == "g6w":
        return _exact(group["travelmm"], group["turns"])
    if node == "x4b":
        return _exact(p["r2h"], p["g6w"])
    if node == "t9m":
        return abs(group["counter"][0] - group["main"][0])
    if node == "c1v":
        return abs(group["counter"][1] - group["main"][1])
    if node == "b5s":
        squared = p["t9m"] ** 2 + p["c1v"] ** 2
        distance = isqrt(squared)
        if distance ** 2 != squared:
            raise ValueError("Nonintegral centre distance")
        return distance
    if node == "w7k":
        return _exact(2 * p["b5s"], group["moduleum"])
    if node == "p3n":
        return p["e0r"] * (p["e0r"] - 1)
    if node == "m8x":
        return p["u6h"] - p["v4z"]

    teeth = set(group["teeth"])
    required = p["w7k"]
    meshes = [(x, required - x) for x in teeth
              if x < required - x and required - x in teeth]
    if node == "e0r":
        return len(meshes)
    # Two different unordered complementary pairs share no tooth count.
    trains = permutations(meshes, 2)
    if node == "l9d":
        return sum(_period(a, b, c, d) <= 115 for (a, b), (c, d) in trains)
    radius = 0 if node in ("u6h", "i3g") else 9
    designs = []
    for (a, b), (c, d) in trains:
        repeat = _period(a, b, c, d)
        if node != "k7q" and repeat > 115:
            continue
        limit = _allowance(a, b, c, d, p["f0p"], p["x4b"], radius)
        designs.append((limit, repeat))
    if node in ("u6h", "v4z"):
        return sum(limit <= 25_000 for limit, repeat in designs)
    if node in ("i3g", "k7q", "a1t"):
        return min(limit for limit, repeat in designs)
    if node == "d8c":
        return min(repeat for limit, repeat in designs if limit == p["a1t"])
    raise KeyError(node)


def answer(field, node_id, group, parents):
    """Return a single integer using only the local observation and parents."""
    if field == "math":
        return _math(node_id, group, parents)
    if field == "science":
        return _science(node_id, group, parents)
    if field == "engineering":
        return _engineering(node_id, group, parents)
    raise KeyError(field)
