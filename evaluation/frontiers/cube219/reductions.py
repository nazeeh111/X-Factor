"""Direct integer checks at the 220-edge threshold."""
from itertools import combinations, combinations_with_replacement


def require(test, reason):
    if not test:
        raise ArithmeticError(reason)


def layers():
    tight = []
    for k in range(220 // 9 + 1):
        for p in range(3):
            if (k + p) % 2:
                continue
            e = 111 - (k + p) // 2
            require(e >= 98, "edge floor")
            if e == 98:
                tight.append((k, p))
    require(tight == [(24, 2)], "tight endpoint cases")
    excluded = {sum(1 << i for i in frame) for r in range(5) for frame in combinations(range(9), r)}
    tests = distinct = sharp = 0
    for extras in combinations_with_replacement(range(9), 4):
        widths = [24 + extras.count(i) for i in range(9)]
        if all(k % 2 == 0 for k in widths):
            continue
        distinct += 1
        minima = sum(1 << i for i, k in enumerate(widths) if k == 24)
        require(max(widths) <= 27 and minima.bit_count() >= 5, "minimum ties")
        for taken in excluded:
            require(minima & ~taken, "cannot avoid four end transitions")
            sharp += (minima & ~taken).bit_count() == 1
            tests += 1
        for w in widths:
            for p in range(3):
                if (w + p) % 2 == 0:
                    require(101 + (w + p) // 2 <= 115, "large opposite layer")
    require(distinct and sharp, "tie control inactive")
    print("Tight (width, endpoints)", tight, "patterns", distinct, "end restrictions", tests, "sharp", sharp)


def cap(a, e):
    if a == 56:
        return 45 if e <= 42 else min(51, max(e, min(e + 3, 48)))
    return e - 4 if e <= 48 else e - 1 if e <= 51 else 55


def width(a, upper):
    return max(0, 98 - upper - cap(a, upper), 2 * (98 - upper - (111 - a)))


def orientation():
    # Rows of allowed pairs read directly from the intended partition.
    left = dict(zip(range(41, 56), (45, 45, 46, 47, 48, 48, 48, 48, 49, 50, 51, 51, 51, 51, 51)))
    right = dict(zip(range(46, 55), (42, 43, 44, 48, 49, 50, 55, 55, 55)))
    seen = {56: 0, 55: 0}
    intervals = 0
    for x in range(56):
        for y in range(55):
            for t in range(14):
                if x + y + t < 98 or x + y < 7 * t:
                    continue
                if 2 * x + t > 112 or 2 * y + t > 110:
                    continue
                first = y <= left.get(x, -1)
                require(first != (x <= right.get(y, -1)), "orientation overlap or gap")
                a, e, f = (56, x, y) if first else (55, y, x)
                seen[a] += 1
                require(e >= (41 if a == 56 else 46), "edge floor")
                require(f <= cap(a, e), "catalogue cap")
                for upper in range(e, a + 2):
                    # A partial first mask can have an edge upper bound above a.
                    lo = width(a, upper)
                    require(lo <= t and lo <= width(a, e), "premature width cutoff")
                    require(f <= 111 - a - max(1, (lo + 1) // 2), "partner capacity")
                    intervals += 1
                for hi in range(t, 14):
                    f_upper = min(cap(a, e), 111 - a - max(1, (hi + 1) // 2))
                    require(e + hi + f_upper >= 98, "largest width shortcut")
    require(seen == {56: 817, 55: 465}, "scalar coverage")
    print("Admissible integer triples by first size", seen, "width-bound checks", intervals)


def inner():
    for a, minimum in [(56, 41), (55, 46)]:
        low = 28
        examples = set()
        for left in range(28):
            for right in range(a - 28):
                if a == 56 and left < right:
                    continue
                for u in range(8):
                    if left + right + u < minimum or left + right < 6 * u:
                        continue
                    if 2 * left + u > 56 or 2 * right + u > 2 * (a - 28):
                        continue
                    low = min(low, left)
                    examples.add((left, right, u))
        require(low == (18 if a == 56 else 16), "28-face floor")
        print("Size", a, "minimum first 28-face edge count", low, "feasible triples", len(examples))


if __name__ == "__main__":
    layers()
    orientation()
    inner()
