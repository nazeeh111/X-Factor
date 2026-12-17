"""Integer evaluation of the individual questions, from local arguments only."""
from itertools import combinations, permutations, product
from math import gcd, isqrt, lcm


def _quotient(x, y):
    q, remainder = divmod(x, y)
    if remainder:
        raise ValueError("Expected exact integer conversion")
    return q


def _ceiling(x, y):
    return -(-x // y)


def _distance(a, b):
    d = abs(a - b)
    return min(d, 36 - d)


def _conflicts(group):
    m = 0
    for a, b in combinations(group["offsets"], 2):
        m |= 1 << (_distance(a, b) - 1)
    return m


def _anchored(mask, size):
    # Translate a selected centre to 0. Enumerate increasing remaining centres.
    compatible = []
    for a in range(36):
        allowed = 0
        for b in range(a + 1, 36):
            if not (mask >> (_distance(a, b) - 1)) & 1:
                allowed |= 1 << b
        compatible.append(allowed)

    def extend(centres, available, remaining):
        if remaining == 0:
            yield centres
            return
        while available.bit_count() >= remaining:
            bit = available & -available
            available ^= bit
            b = bit.bit_length() - 1
            yield from extend(centres + (b,), available & compatible[b], remaining - 1)

    yield from extend((0,), compatible[0], size - 1)


def _maximum(mask, bound):
    for size in range(bound, 0, -1):
        if next(_anchored(mask, size), None) is not None:
            return size
    return 0


def _canonical(centres, reflect):
    # Every lexicographically first image of a nonempty set contains zero.
    return min(tuple(sorted((sign * (x - origin)) % 36 for x in centres))
               for sign in ((1, -1) if reflect else (1,)) for origin in centres)


def _score(centres, group):
    return sum(_distance(a, b) in group["favoured"] for a, b in combinations(centres, 2))


def _gap(centres):
    return max(b - a for a, b in zip(centres, centres[1:] + (36,)))


def _math(node, group, p):
    if node in ("q4r", "b6w", "a3v"):
        return len(group["offsets"])
    if node in ("z8u", "q0d", "m9g"):
        return _conflicts(group)
    if node == "h2b":
        return _maximum(p["z8u"], 36 // p["q4r"])
    if node == "y7j":
        return _maximum(p["q0d"], 36 // p["b6w"])
    if node == "c5e":
        return _maximum(p["m9g"], 36 // p["a3v"])
    if node == "f2p":
        return p["z8u"] | p["q0d"]
    if node == "k8c":
        return _maximum(p["f2p"], min(p["h2b"], p["y7j"]))
    if node == "u4n":
        return p["f2p"] | p["m9g"]
    if node == "g6a":
        return _maximum(p["u4n"], min(p["k8c"], p["c5e"]))
    if node == "d5k":
        return 2 * p["p0f"] - p["e1t"]
    points = _anchored(p["u4n"], p["g6a"])
    if node == "r9x":
        return _quotient(36 * sum(1 for _ in points), p["g6a"])
    if node in ("e1t", "p0f"):
        return len({_canonical(x, node == "p0f") for x in points})
    if node == "w8m":
        return max(_score(x, group) for x in points)
    best = (x for x in points if _score(x, group) == p["w8m"])
    if node == "t3z":
        return min(_gap(x) for x in best)
    if node == "n7s":
        return len({_canonical(x, True) for x in best if _gap(x) == p["t3z"]})
    raise KeyError(node)


def _fit(group, grid):
    for value in grid:
        residuals = [abs(temp * value - reading) for temp, reading in group["observations"]]
        yield max(residuals), sum(residuals), value


def _models(c, g):
    return product(range(c - 1, c + 2), range(g - 1, g + 2))


def _rise(c, g, heat, slots):
    # Exact numerator and denominator in mK for sustained power from zero.
    d = (c + 2 * g) ** slots
    return heat * (d - c ** slots), g * d


def _traces(group, c, g, heat, nominal=False, quota=None):
    # Each model carries a numerator. The step-dependent denominator is shared
    # across all schedules for that model at that step.
    models = [(c, g)] if nominal else list(_models(c, g))
    active = group["active"]
    total = active + group["passive"]
    powers = [[(capacity + 2 * leak) ** t for t in range(total + 1)]
              for capacity, leak in models]

    def search(t, numerators, count):
        if t == total:
            worst = max(_ceiling(1000 * v, powers[i][total]) for i, v in enumerate(numerators))
            yield count, worst
            return
        lower = 0
        if t + 1 == group["sample"]:
            lower = group["samplemin"]
        if group["viewfirst"] <= t + 1 <= group["viewlast"]:
            lower = max(lower, group["viewmin"])
        upper = group["peak"]
        if t + 1 == total:
            upper = min(upper, group["endmax"])
        for on in ((0, 1) if t < active else (0,)):
            used = count + on
            if quota is not None and not used <= quota <= used + max(active - t - 1, 0):
                continue
            following = []
            for i, (capacity, _) in enumerate(models):
                v = capacity * numerators[i] + 2 * heat * on * powers[i][t]
                d = powers[i][t + 1]
                if not lower * d <= v <= upper * d:
                    break
                following.append(v)
            else:
                yield from search(t + 1, following, used)

    yield from search(0, [0] * len(models), 0)


def _science(node, group, p):
    if node in ("g7u", "d5x", "r2n"):
        rows = _fit(group, range(35, 76))
        if node == "g7u":
            return min(a for a, b, c in rows)
        if node == "d5x":
            return min(b for a, b, c in rows if a == p["g7u"])
        return min(c for a, b, c in rows if (a, b) == (p["g7u"], p["d5x"]))
    if node in ("k1z", "f8y", "j6t"):
        rows = _fit(group, range(3, 11))
        if node == "k1z":
            return min(a for a, b, g in rows)
        if node == "f8y":
            return min(b for a, b, g in rows if a == p["k1z"])
        return min(g for a, b, g in rows if (a, b) == (p["k1z"], p["f8y"]))
    if node == "s0q":
        return _quotient(group["millivolts"] * group["milliamps"], 1000)
    if node == "e2g":
        return _quotient(p["s0q"] * group["permille"], 1000)
    if node == "m4w":
        return 2 * p["s0q"]
    if node == "v3b":
        return 1000 * p["e2g"] // (p["j6t"] + 1)
    if node == "b9d":
        return p["u6s"] - p["c0f"]
    if node == "a5j":
        return p["l3p"] * p["m4w"]

    c, g, heat = p["r2n"], p["j6t"], p["e2g"]
    if node == "x8r":
        rises = (_rise(a, b, heat, group["sample"]) for a, b in _models(c, g))
        return min(1000 * n // d for n, d in rises)
    if node in ("t8f", "n1h"):
        target = group["samplemin" if node == "t8f" else "viewmin"]
        if heat <= (g + 1) * target:
            raise ValueError("Unattainable continuous-drive target")
        steps = 0
        while True:
            rises = (_rise(a, b, heat, steps) for a, b in _models(c, g))
            if all(n >= target * d for n, d in rises):
                return steps
            steps += 1
    if node in ("u6s", "c0f", "l3p"):
        rows = _traces(group, c, g, heat, nominal=(node == "u6s"))
        if node == "l3p":
            return min(k for k, _ in rows)
        return sum(1 for _ in rows)
    rows = _traces(group, c, g, heat, quota=p["l3p"])
    if node == "p7e":
        return sum(1 for _ in rows)
    if node == "h8k":
        return min(worst for _, worst in rows)
    raise KeyError(node)


def _pairs(group, tooth_sum):
    teeth = set(group["teeth"])
    return [(a, tooth_sum - a) for a in group["teeth"]
            if 2 * a < tooth_sum and tooth_sum - a in teeth]


def _assemblies(group, tooth_sum):
    # Distinct complementary pairs cannot share a gear.
    for (a, b), (c, d) in permutations(_pairs(group, tooth_sum), 2):
        driver, driven = a * c, b * d
        period = lcm(c // gcd(c, d), driver // gcd(driver, driven))
        yield driver, driven, period


def _errors(assemblies, speed, target, drift, phase_required):
    for driver, driven, period in assemblies:
        if phase_required and period > 115:
            continue
        den = driven * target
        num = abs(speed * driver - den) + drift * driver
        yield _ceiling(1_000_000 * num, den), period


def _engineering(node, group, p):
    if node == "j3c":
        return 1024 * group["rollovers"] + group["closes"] - group["opens"]
    if node == "n8u":
        return _quotient(p["j3c"], group["marks"])
    if node == "f0p":
        return _quotient(60_000 * p["n8u"], group["gatems"])
    if node == "r2h":
        return group["pitchmm"] * group["permin"]
    if node == "g6w":
        return _quotient(group["travelmm"], group["turns"])
    if node == "x4b":
        return _quotient(p["r2h"], p["g6w"])
    if node == "t9m":
        return abs(group["counter"][0] - group["main"][0])
    if node == "c1v":
        return abs(group["counter"][1] - group["main"][1])
    if node == "b5s":
        return isqrt(p["t9m"] ** 2 + p["c1v"] ** 2)
    if node == "w7k":
        return _quotient(2 * p["b5s"], group["moduleum"])
    if node == "e0r":
        return len(_pairs(group, p["w7k"]))
    if node == "p3n":
        return p["e0r"] * (p["e0r"] - 1)
    if node == "m8x":
        return p["u6h"] - p["v4z"]
    assemblies = _assemblies(group, p["w7k"])
    if node == "l9d":
        return sum(period <= 115 for _, _, period in assemblies)
    drift = 0 if node in ("u6h", "i3g") else 9
    errors = _errors(assemblies, p["f0p"], p["x4b"], drift, node != "k7q")
    if node in ("u6h", "v4z"):
        return sum(error <= 25_000 for error, _ in errors)
    if node in ("i3g", "k7q", "a1t"):
        return min(error for error, _ in errors)
    if node == "d8c":
        return min(period for error, period in errors if error == p["a1t"])
    raise KeyError(node)


def answer(field, node_id, group, parents):
    """Evaluate one question using its supplied observations and parent values."""
    if field == "math":
        return _math(node_id, group, parents)
    if field == "science":
        return _science(node_id, group, parents)
    if field == "engineering":
        return _engineering(node_id, group, parents)
    raise KeyError(field)
