"""Independent checks of the cut inequalities and examples. Uses Python 3.10+."""

# Orland et al., arXiv:2607.15270v3, Appendix E.
RECORD = (
    "0120314506210650263143210350236210623607406326012632064830263153"
    "2631203623402362016236075063260126320652362013412013261021562102"
    "630210674601206320126048162013512013261021462102630210675601206"
)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def path(word):
    vertices = [0]
    for c in word:
        check(c in "012345678", "bad coordinate")
        v = vertices[-1] ^ (1 << int(c))
        check(v not in vertices, "repeated vertex")
        check(all((v ^ x).bit_count() != 1 for x in vertices[:-1]), "chord")
        vertices.append(v)
    return set(vertices)


def adjacent(s, x, n):
    return {x ^ (1 << j) for j in range(n)} & s


def counts(s, n):
    return [sum(x < (y := x ^ (1 << j)) and y in s for x in s) for j in range(n)]


def forest(s, n):
    # Connected component sizes and edge counts, without peeling paths.
    left = set(s)
    while left:
        stack = [left.pop()]
        v = degree = 0
        while stack:
            x = stack.pop()
            nb = adjacent(s, x, n)
            if len(nb) > 2:
                return False
            v += 1
            degree += len(nb)
            stack.extend(nb & left)
            left.difference_update(nb)
        if degree != 2 * (v - 1):
            return False
    return True


def split(s, j):
    bit = 1 << j
    layers = (set(), set())
    for v in s:
        layers[bool(v & bit)].add(v % bit + (v // (2 * bit)) * bit)
    return layers


def audit(s, n, *, labelled=False):
    # All labelled Q4 inputs are enumerated. One oriented cut covers every symmetry.
    used = counts(s, n)
    space = set(range(1 << (n - 1)))
    misses = 0
    for j in ([n-1] if labelled else range(n)):
        p, q = split(s, j)
        for a, b in ([(p,q)] if labelled else [(p,q), (q,p)]):
            cross = a & b
            t = len(cross)
            ca, cb = counts(a, n - 1), counts(b, n - 1)
            check(t == used[j] and sum(ca + cb) + t == sum(used), "split count")
            check(not sum(counts(cross, n - 1)), "crossing square")
            deficit = len(space) - len(s)
            if t == min(used):
                h = len(space) // 2 - len(a)
                for r in range(2, n):
                    subtotal = sum(sorted(ca)[:r])
                    check((r - 1) * t <= 2 * subtotal + r * h, "direction bound")
                    if r in (3, 4):
                        check((r - 1) * t <= 3 * subtotal + 2 * h, "small-face bound")
            neighbors = set()
            for m, x in enumerate([None] + sorted(cross)):
                if x is not None:
                    neighbors.update(adjacent(space - a, x, n - 1))
                free = space - a - neighbors
                check(len(neighbors) <= deficit + t + m, "neighborhood")
                check(len(free - b) <= deficit + t + m - len(neighbors), "omissions")
                outside = sum(cb) - sum(counts(free & b, n - 1))
                check(outside <= 2 * t, "free graph")
                misses += m == t and outside > t
    return misses


def main():
    lower = path(RECORD)
    check(len(lower) == 192, "expected 191 edges")
    check(sorted(counts(lower, 9)) == [2, 4, 9, 9, 26, 29, 35, 38, 39], "wrong path profile")
    for bad, reason in [("00", "repeated vertex"), ("010", "chord"), ("9", "bad coordinate")]:
        try:
            path(bad)
        except ValueError as error:
            check(str(error) == reason, "incorrect rejection")
        else:
            raise ValueError("bad path accepted")
    for i in range(9):
        for s in split(lower, i):
            check(forest(s, 8), "invalid 8-face")
            check(sum(not adjacent(s, x, 8) for x in s) <= 2, "isolate bound")
            audit(s, 8)
    print("Verified all 18 layers of the 191-edge example and rejected three invalid paths.")
    full = {x for x in range(256) if ((x & 7) in (0, 1, 3, 7)) == ((x >> 3).bit_count() % 2 == 0)}
    check(forest(full, 8) and len(full) == 128 and sum(counts(full, 8)) == 96, "product")
    check(all(adjacent(full, x, 8) for x in full), "product isolate")
    audit(full, 8)
    print("The alternating product has 128 vertices, 96 edges and no isolates.")
    valid = missed = 0
    for mask in range(1 << 16):
        s = {v for v in range(16) if mask >> v & 1}
        if forest(s, 4):
            check(len(s) <= 8, "Q4 cardinality")
            missed += audit(s, 4, labelled=True)
            valid += 1
    check(valid == 14911, "Q4 forest census")
    check(audit({0, 8, 9, 11}, 4) > 0 and missed == 2640, "one-charge control")
    print(f"Checked {valid} Q4 forests. Replacing 2t by t failed {missed} inequalities.")


if __name__ == "__main__":
    main()
