"""Direct integer checks for the size, width, orientation and 28-face bounds."""


def require(test, reason):
    if not test:
        raise ArithmeticError(reason)


def layers():
    tight = []
    for k in range(221 // 9 + 1):
        for p0 in range(3):
            pair = [p0, 2 - p0]
            if any((k + p) % 2 for p in pair):
                continue
            p = min(pair)
            e = 111 - (k + p) // 2
            require(e >= 99 and p <= 1, "endpoint choice")
            if e == 99:
                tight.append((k, p0))
    require(tight == [(23, 1), (24, 0), (24, 2)], "tight endpoint cases")
    print("Edge floor 99 at (width, endpoints in layer zero)", tight)


def cap(a, e):
    if a == 56:
        return {42: 45, 43: 46}.get(e, 54)
    return {46: 43, 47: 44}.get(e, 55)


def width(a, upper):
    return max(0, 99 - upper - cap(a, upper), 2 * (99 - upper - (111 - a)))


def orientation():
    # Rows of allowed pairs read directly from the intended partition.
    left = dict(zip(range(42, 56), (45, 46, 47, 48, 48, 48, 48, 49, 50, 51, 51, 51, 51, 51)))
    right = dict(zip(range(46, 55), (42, 43, 44, 48, 49, 50, 55, 55, 55)))
    seen = {56: 0, 55: 0}
    intervals = 0
    for x in range(56):
        for y in range(55):
            for t in range(14):
                if x + y + t < 99 or x + y < 7 * t:
                    continue
                if 2 * x + t > 112 or 2 * y + t > 110:
                    continue
                first = y <= left.get(x, -1)
                require(first != (x <= right.get(y, -1)), "orientation overlap or gap")
                a, e, f = (56, x, y) if first else (55, y, x)
                seen[a] += 1
                require(e >= (42 if a == 56 else 46), "edge floor")
                require(f <= cap(a, e), "catalogue cap")
                for upper in range(e, a + 2):
                    # A partial first mask can have an edge upper bound above a.
                    lo = width(a, upper)
                    require(lo <= t and lo <= width(a, e), "premature width cutoff")
                    require(f <= 111 - a - max(1, (lo + 1) // 2), "partner capacity")
                    intervals += 1
                for hi in range(t, 14):
                    f_upper = min(cap(a, e), 111 - a - max(1, (hi + 1) // 2))
                    require(e + hi + f_upper >= 99, "largest width shortcut")
    require(seen == {56: 705, 55: 403}, "scalar coverage")
    print("Admissible integer triples by first size", seen, "width-bound checks", intervals)


def inner():
    for a, minimum in [(56, 42), (55, 46)]:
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
