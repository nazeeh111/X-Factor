"""Independent arithmetic and finite controls for the layer reductions."""
from itertools import combinations


def check(ok, reason):
    if not ok:
        raise ArithmeticError(reason)


def numerical():
    for length, target in [(220, 111), (221, 111), (222, 112)]:
        tight = []
        for v in range((length + 2) // 2, 129):
            for k in range(length // 9 + 1):
                for p in range(3):
                    if (k + p) % 2:
                        continue
                    edges = v - (k + p) // 2
                    check(edges >= v - 13, "degree floor")
                    if v == target and edges == v - 13:
                        tight.append((k, p))
                    if v > 112:
                        cap = 99 if v == 113 else 100 if v == 114 else 101
                        check(edges > cap, "earlier premise insufficient")
        check(tight == [(24, 2)], "extremal width or endpoint count")
        print("Length", length, "first layer size", target, "tight (width, endpoints)", tight)

    for v in [111, 112]:
        balanced = larger = 0
        for a in range(56, 65):
            b = v - a
            for e in range(a):
                for f in range(b):
                    for t in range(14):
                        if e + f + t < v - 13 or e + f < 7 * t:
                            continue
                        if max(2 * e + t - 2 * a, 2 * f + t - 2 * b) > 0:
                            continue
                        if a == 56:
                            if v == 112:
                                check(max(e, f) >= 44, "balanced edge floor")
                                balanced += 1
                            continue
                        larger += 1
                        delta = 112 - v
                        check(e + f + delta + t >= 99 and e + f + delta >= 7 * t
                              and 2 * (f + delta) + t <= 2 * (b + delta)
                              and f + delta < b + delta, "common generator")
        print("Size", v, "scalar cases with A >= 57", larger, "balanced 112 cases", balanced)
    widths = [max(44 - u, 6 * u) for u in range(8)]
    check(min(widths) == 38, "28 + 28 floor")
    print("Minimum sum of 28-face edge counts", min(widths))


def ordinary(mask, n):
    """Direct degrees and connected components by ordinary label traversal."""
    vertices = {i for i in range(1 << n) if mask >> i & 1}
    adjacent = {i: {j for j in vertices if (i ^ j).bit_count() == 1} for i in vertices}
    if any(len(a) > 2 for a in adjacent.values()):
        return False
    remaining = vertices.copy()
    while remaining:
        stack = [remaining.pop()]
        seen = set(stack)
        while stack:
            here = stack.pop()
            for nxt in adjacent[here] - seen:
                seen.add(nxt)
                stack.append(nxt)
                remaining.remove(nxt)
        if sum(len(adjacent[y]) for y in seen) != 2 * len(seen) - 2:
            return False
    return True


def directional():
    freq = [[sum(1 for y in range(8) if y < (y ^ (1 << j))
                 and mask >> y & 1 and mask >> (y ^ (1 << j)) & 1)
             for j in range(3)] for mask in range(256)]
    legal = checked = tight = 0
    for mask in range(1 << 16):
        a, b = mask & 255, mask >> 8
        if not ordinary(mask, 4):
            continue
        legal += 1
        check(mask.bit_count() <= 8, "Q4 size cap")
        if a.bit_count() != b.bit_count() or sum(freq[a]) != sum(freq[b]):
            continue
        if freq[a].count(0) > freq[b].count(0):
            a, b = b, a
        t = (a & b).bit_count()
        if not t or min(x + y for x, y in zip(freq[a], freq[b])) < t:
            continue
        z = freq[a].count(0)
        h = 4 - b.bit_count()
        candidates = sorted(c for c in freq[a] if c >= t)
        spend = sum(max(0, c - h) for c in candidates[:z])
        check(len(candidates) >= z and spend <= t, "unused-axis tie rule")
        checked += 1
        tight += spend == t
    check(legal == 14911 and checked, "empty independent Q4 control")
    print("Q4 legal masks", legal, "ordered ties", checked, "cost attained", tight)


def private_loss():
    # One parity in Q4, folded onto the first three bits.
    near = [sum(1 << (x ^ k) for k in (0, 1, 2, 4)) for x in range(8)]
    union = [0] * 256
    for s in range(1, 256):
        k = (s & -s).bit_length() - 1
        union[s] = union[s ^ (1 << k)] | near[k]
    tests = sharp = 0
    for s in range(256):
        source = [1 << i for i in range(8) if s >> i & 1]
        if len(source) < 2:
            continue
        pairs = tuple(combinations(source, 2))
        for rich in range(256):
            count = (union[s] & rich).bit_count()
            private = sorted((count - (union[s ^ x] & rich).bit_count() for x in source), reverse=True)
            base = private[0] + private[1]
            for x, y in pairs:
                cost = count - (union[s ^ x ^ y] & rich).bit_count()
                check(cost <= base + 2, "two omissions")
                sharp += cost == base + 2
                tests += 1
    check(sharp, "missed sharp private-neighbour bound")
    print("Omission pairs", tests, "needing both common neighbours", sharp)


if __name__ == "__main__":
    numerical()
    directional()
    private_loss()
