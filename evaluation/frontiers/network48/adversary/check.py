"""Exhaust projected constraints for the order-48 short-cycle argument.

Run with python3 check.py. No search through whole graphs or proof files.
"""
from collections import Counter
from itertools import combinations, combinations_with_replacement, permutations, product


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def square():
    # Edges of the matching are numbered by their left child.
    # A child i on the left belongs to attachment i//3, its partner to p[i]//3.
    tested = complete = options = 0
    for p in permutations(range(6)):
        tested += 1
        left = [i // 3 for i in range(6)]
        right = [j // 3 for j in p]
        if len(set(zip(left, right))) < 4:
            continue  # an opposite pair of attachments lies too far apart
        complete += 1
        # A Z vertex meets the left child of i and the right child of j.
        # Check all routes of length <= 3 to the four attachments.
        allowed = [(i, j) for i, j in product(range(6), repeat=2)
                   if left[i] != left[j] and right[i] != right[j]]
        options += len(allowed)
        # Two Z vertices close via this axis must have a matching edge in common.
        color = [a ^ b for a, b in zip(left, right)]
        check(set(color) == {0, 1}, p)
        check(all(color[i] == color[j] for i, j in allowed), p)
        # Every edge meets Z, so both colors must occur in each axis.
    check((tested, complete, options) == (720, 648, 6480), (tested, complete, options))
    signatures = list(product(range(2), repeat=2))
    supports = [s for k in range(1, 5) for s in combinations(signatures, k)]
    varying = [s for s in supports if all(len(set(x)) == 2 for x in zip(*s))]
    check(len(varying) == 7, varying)

    def close(s):
        return all(a == c or b == d for (a, b), (c, d) in combinations(s, 2))
    check(any(len(s) == 2 and close(s) for s in supports), "square control")
    check(not any(map(close, varying)), varying)
    print(f"Square: {tested} matchings, {complete} cover attachments, "
          f"{options} Z choices, {len(varying)} varying supports, 0 survive")


def pentagon_profiles():
    # Count duplicates separately at all five roots for every index subset.
    # The m*(m-1) extra walks end on A. The remaining ones end on b.
    def cost(indices):
        m = len(indices)
        return m * (m - 1) + sum(max(0, sum((i - j) % 5 in (0, 1, 4)
                                            for j in indices) - 1)
                                 for i in range(5))
    costs = [min(map(cost, combinations(range(5), m))) for m in range(1, 5)]
    profiles = []
    tested = 0
    for e, n2, n3, n4 in product(range(16), range(16), range(11), range(8)):
        n1 = 30 - 2 * e - 2 * n2 - 3 * n3 - 4 * n4
        if n1 < 0:
            continue
        tested += 1
        counts = n1, n2, n3, n4
        z = 33 - sum(counts)
        if 2 * e + sum(c * n for c, n in zip(costs, counts)) > 15:
            continue
        if sum((4 - m) * (m - 1) * n for m, n in enumerate(counts, 1)) < z:
            continue
        check(e == n3 == n4 == 0, (e, counts))
        profiles.append((n1, n2, z))
    print(f"Pentagon: costs {costs}, {tested} layer profiles, "
          f"survive (singles, doubles, Z) = {profiles}")
    return profiles


def single_totals(n):
    # Choose numbers of other singles, doubles and vertices of Z at one single.
    # A single neighbor can supply one distant index and a double at most two.
    possible = [(d, z) for s, d, z in product(range(4), repeat=3)
                if s + d + z == 3 and s + 2 * d >= 2]
    totals = {(0, 0)}
    for _ in range(n):
        totals = {(a + d, b + z) for a, b in totals for d, z in possible}
    return totals


def intersection_patterns(edges):
    # Each full double gives an edge between its two attachments. Return
    # all pairs of full doubles which intersect on the A side.
    return frozenset((i, j) for i, j in combinations(range(len(edges)), 2)
                     if set(edges[i]).intersection(edges[j]))


def can_supply(required, size, degree_cap=2):
    # All possible attachment pairs for a full double, with two labels per index.
    # Enumerate actual edge sets rather than assuming the forbidden star argument.
    pairs = [(a, b) for a, b in combinations(range(10), 2)
             if (a // 2 - b // 2) % 5 in (2, 3)]
    candidates = set()
    for edges in combinations(pairs, size):
        if max(Counter(a for edge in edges for a in edge).values()) <= degree_cap:
            candidates.add(intersection_patterns(edges))
    # Try every labeling of the full doubles on the Z side before comparing.
    for need in required:
        for p in permutations(range(size)):
            labeled = {tuple(sorted((p[i], p[j]))) for i, j in need}
            if any(labeled <= have for have in candidates):
                return True
    return False


def pentagon():
    cases = Counter()
    demands = {}
    triangular = Counter()
    row_sets = 0
    for singles, q, z in pentagon_profiles():
        totals = single_totals(singles)
        for lengths in combinations_with_replacement(range(3), q):
            h = sum(lengths)  # total double-Z incidences
            for r in range(2 * z + 1):
                if h < z + 2 * r:  # each Z vertex needs 1 + internal degree
                    continue
                t = 2 * q - h
                if not any(d <= t and s == 4 * z - 2 * r - h for d, s in totals):
                    continue
                check(r <= 1, (r, lengths))
                # By permuting Z, the unique internal edge (if any) is {0,1}.
                # Each double is represented by the set of its Z neighbors.
                blocks = [combinations_with_replacement(combinations(range(z), k), n)
                          for k, n in Counter(lengths).items()]
                for parts in product(*blocks):
                    row_sets += 1
                    rows = sum(parts, ())
                    supplied = Counter(v for row in rows for v in row)
                    if not all(1 + (v < 2 * r) <= supplied[v] <= 4 - (v < 2 * r)
                               for v in range(z)):
                        continue
                    # Keep rows that would form a triangle as an extra stress test.
                    tally = triangular if r and (0, 1) in rows else cases
                    tally[q, t, r] += 1
                    full = [set(row) for row in rows if len(row) == 2]
                    need = set()
                    for i, j in combinations(range(len(full)), 2):
                        x, y = full[i], full[j]
                        if x & y or (r and x & {0, 1} and y & {0, 1}):
                            continue
                        need.add((i, j))
                    demands.setdefault(len(full), set()).add(frozenset(need))
    check(row_sets == 225079, row_sets)
    print(f"Pentagon: {row_sets} row multisets, surviving (q,t,r) counts {dict(cases)}")
    print(f"Pentagon: extra rows with a triangle {dict(triangular)}")
    check(triangular == {(5, 0, 1): 105}, triangular)
    check(cases == {(3, 0, 0): 15, (4, 1, 0): 105,
                    (4, 0, 0): 315, (5, 0, 1): 90}, cases)
    for size, required in sorted(demands.items()):
        check(not can_supply(required, size), (size, required))
    check(can_supply(demands[3], 3, degree_cap=3), "pentagon control")
    print(f"Pentagon: {sum(cases.values())} patterns and "
          f"{sum(triangular.values())} extra patterns, 0 survive "
          "attachment assignment. Both relaxed controls pass.")


if __name__ == "__main__":
    square()
    pentagon()
