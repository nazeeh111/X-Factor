"""A surviving split at the next threshold, and a test that discards it."""
from itertools import combinations
from controls import adjacent, check, counts, forest


def unpack(lo, hi):
    bits = lo | (hi << 64)
    return {v for v in range(128) if bits >> v & 1}


# Each 64-bit limb indexes one half of the same 7-cube, low limb first.
A = unpack(10836058273164585109, 1612686237068002658)
J = unpack(1585549643339530240, 18085402908819520)
G = unpack(38421783154955816, 12178298543131736073)
cube = set(range(128))
N = set().union(*(adjacent(cube - A, x, 7) for x in J))
U = cube - A - N


def eligible(free):
    # An occupied y in N needs total degree at most two in J union free
    # and cannot become a third neighbor of a retained free vertex.
    return {
        y for y in N
        if len(adjacent(free | J, y, 7)) <= 2
        and all(len(adjacent(free, z, 7)) < 2 for z in adjacent(free, y, 7))
    }



def crossings(t):
    neighbors = {v: adjacent(cube - A, v, 7) for v in A}
    ends = {v for v in A if len(neighbors[v]) == 6}
    isolates = {v for v in A if len(neighbors[v]) == 7}

    def visit(j, pool, outside):
        left = t - len(j)
        if len(outside) > 14 + t + len(j) or len(pool) < left:
            return
        if not left:
            yield j, cube - A - outside, 14 + 2*t - len(outside)
            return
        while len(pool) >= left:
            x = pool.pop()
            yield from visit(j | {x}, pool - adjacent(A, x, 7), outside | neighbors[x])

    for z in range(len(isolates)-2, len(isolates)+1):
        for chosen in combinations(isolates, z):
            yield from visit(set(chosen), set(ends), set().union(*(neighbors[x] for x in chosen)))


def residuals(f, can_omit, room, minimum):
    ns = {x: adjacent(f, x, 7) for x in f}
    if sum(min(2, len(row)) for row in ns.values()) < 2*minimum:
        return
    x = max(ns, key=lambda v: len(ns[v]))
    if len(ns[x]) <= 2:
        yield f
        branch = can_omit.copy()
    else:
        branch = ({x} | set(sorted(ns[x])[:3])) & can_omit
    if room:
        for v in sorted(branch):
            can_omit.remove(v)
            yield from residuals(f - {v}, can_omit.copy(), room - 1, minimum)


def all_crossings():
    checked = survived = 0
    # A carries at least as many edges as B, since their sizes tie.
    # 101 <= 2*45+t and 7*t <= 2*45 force t in {11, 12}.
    for t in (11, 12):
        for j, u, room in crossings(t):
            checked += 1
            if sum(max(0, t-a-b) for a, b in zip(counts(A, 7), counts(u, 7))) > 2*t:
                continue
            for g in residuals(u, u.copy(), room, 101-45-3*t):
                survived += 1
                check(j == J and g == G, "extra candidate")
    check((checked, survived) == (5266, 1), "fixed layer count")
    print("Of 5,266 crossing sets passing the neighborhood test, only the same residual survives.")


def main():
    ca = sorted(counts(A, 7))
    t, h = len(J), 64 - len(A)
    check((len(U), len(N)) == (37, 34), "residual universe")
    check((len(A), sum(ca), t) == (57, 45, 12) and forest(A, 7), "wrong A")
    check(J <= A and not sum(counts(J, 7)), "crossing square")
    check(all(len(adjacent(A, x, 7)) <= 1 for x in J), "saturated crossing")
    check(sum(not adjacent(A, x, 7) for x in A - J) == 1, "uncovered isolates")
    check(7*t <= 2*sum(ca) and 2*sum(ca)+t >= 101, "edge screen")
    for r in range(2, 8):
        check((r-1)*t <= 2*sum(ca[:r])+r*h, "direction screen")
        if r in (3, 4):
            check((r-1)*t <= 3*sum(ca[:r])+2*h, "small-face screen")
    for m in range(t+1):
        for partial in combinations(J, m):
            nb = set().union(*(adjacent(cube - A, x, 7) for x in partial))
            check(len(nb) <= 14+t+m, "neighborhood")
    need = sum(max(0, t-a-u) for a, u in zip(counts(A, 7), counts(U, 7)))
    room = 14 + 2*t - len(N)
    minimum = 101 - sum(ca) - t - 2*t
    check((need, room, minimum) == (24, 4, 20), "free-part screen")
    check(G <= U and len(U - G) == room and forest(G, 7), "residual")
    check(sum(counts(G, 7)) >= minimum, "residual edges")
    check((57 - t - len(G), len(eligible(G))) == (12, 6), "contacts")
    print("The relaxation accepts A and J. This residual needs 12 contacts, at most 6 fit.")

    # Enumerate every residual with <=4 omissions, independently of the
    # C++ branching order. Keep cycles to make the exclusion stronger.
    subsets = valid = possible = 0
    nb = {v: adjacent(U, v, 7) for v in U}
    for k in range(room + 1):
        for removed in combinations(U, k):
            subsets += 1
            f = U.difference(removed)
            if any(len(nb[v] & f) > 2 for v in f):
                continue
            if sum(len(nb[v] & f) for v in f) < 2*minimum:
                continue
            valid += 1
            possible += len(eligible(f)) >= 57-t-len(f)
    print(f"Residuals tested {subsets}, degree and edge survivors {valid}, contact survivors {possible}.")
    check((subsets, valid, possible) == (74519, 1, 0), "fixed split is unresolved")
    all_crossings()


if __name__ == "__main__":
    main()
