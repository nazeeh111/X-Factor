"""Check the scientific statement directly on finite semigroups, including adverse examples."""
from collections import Counter
from itertools import combinations, combinations_with_replacement
from math import gcd
import time


def check(ok, name):
    if not ok:
        raise ValueError(name)


def generated(primitives, limit):
    # Bit k means a generated element k, by taking arbitrary multiples of each primitive.
    mask = (1 << limit)-1
    bits = 1
    for step in primitives:
        while step < limit:
            bits |= (bits << step) & mask
            step *= 2
    return bits


def covers(m, rest):
    # A weight below 4m cannot use four factors. It suffices to exempt a largest offset.
    residues = sorted(a % m for a in rest)
    if len(residues) <= 1:
        return bool(rest)
    wanted = set(range(0, residues[-2], gcd(m, *rest))) - {0}
    for size in range(1, 4):
        for w in combinations_with_replacement(rest, size):
            raw = sum(a % m for a in w)
            if raw in wanted and sum(w) <= 3*m + raw:
                wanted.remove(raw)
        if not wanted:
            return True
    return False


def values(primitives, c, bits=None):
    m, *rest = primitives
    check(m > 0 and all(m < x < c for x in rest), "Scope")
    if bits is None:
        bits = generated(primitives, c+m)
    check((bits >> (c-1)) & 1 == 0, "Wrong conductor")
    left = bits & ((1 << c) - 1)
    # Any sum has at least one primitive summand after regrouping.
    sums = 0
    for p in primitives:
        sums |= (left ^ 1) << p
    check(left & ~sums == 1 + sum(1 << a for a in primitives), "Wrong left primitives")
    threshold = (sums >> c) & ((1 << m)-1)
    check(threshold == (bits >> c) & ((1 << m)-1), "Decomposition mismatch")
    q = (c+m-1)//m
    l, d = left.bit_count(), threshold.bit_count()
    return l, d, len(primitives)*l - q*d + q*m - c


def direct(primitives, c):
    """Slow challenge using only membership and pairwise decomposability."""
    m = min(primitives)
    S = {0}
    for z in range(1, c):
        if any(z-a in S for a in primitives):
            S.add(z)
    sums = {x+y for x in S if x for y in S if y}
    check(c-1 not in S and S-sums-{0} == set(primitives), "Wrong semigroup")
    count = sum(d in sums for d in range(c, c+m))
    q = (c+m-1)//m
    return len(S), count, len(primitives)*len(S)-q*count + q*m - c


def ties():
    m = 31
    for k in (4, 5):
        T = (m, m+1, m+k, 2*m-1)
        c = 4*m-6
        check(direct(T, c) == values(T, c), "Tie fixture")
        target = k-1
        candidates = [(sum(t), sum(a % m for a in t))
                      for size in range(1, 5) for t in combinations_with_replacement(T[1:], size)
                      if sum(t) % m == target]
        best = min(candidates)
        check(covers(m,T[1:]) == (k == 4), "Wrong residue boundary")
        check(best[0] == 3*m+target and (best[0], m+target) in candidates, "No carry test")
        check(best[1] == (target if k == 4 else m+target), "Wrong tie treatment")


def main():
    start = time.process_time()
    ties()
    for p, c, expected in [((14,22,23),56,-1), ((19,26,27),90,-1)]:
        actual = values(p, c)
        check(not covers(p[0], p[1:]) and actual == direct(p, c) and actual[2] == expected,
              f"Negative control {p,c,actual}")
    m = 136
    family = [(m,m+1,m+k,3*m//2) for k in (2,3,4)]
    # Include a nontrivial common divisor, a higher primitive, and a sparse digit basis.
    for p, c in [(row,5*m) for row in family] + [
            ((76, 78, 84, 114), 380), ((59,60,61,63,67,89), 236),
            ((47,48,51,112), 235)]:
        raw = values(p,c)
        check(raw == direct(p,c) and covers(p[0],p[1:]) and raw[2] >= 0, f"Control {p,c,raw}")
        print(p, "conductor", c, "L D E", *raw)
    counts = Counter()
    for m in range(2, 17):
        for length in range(1, m):
            for rest in combinations(range(m+1, 2*m), length):
                p = (m,*rest)
                accepted = covers(m,rest)
                large = generated(p,7*m)
                for c in range(3*m+1,6*m+1):
                    if (large >> (c-1)) & 1:
                        continue
                    L,D,E = values(p,c,large)
                    if m <= 8:
                        check(direct(p,c) == (L,D,E), "Different direct count")
                        counts["direct"] += 1
                    counts["eligible"] += 1
                    if accepted:
                        check(E >= 0, f"Counterexample {p,c,L,D,E}")
                        counts["covered"] += 1
                        counts["nontrivial"] += (L*len(p) < c)
                        counts["four or more"] += (length >= 3)
                        counts["common divisor"] += (gcd(*p) > 1)
                    elif E < 0:
                        counts["negative outside"] += 1
    check(counts == Counter({"direct":371, "eligible":46429, "covered":7001, "nontrivial":3778,
                             "four or more":2735, "common divisor":4022, "negative outside":2}),
          f"Changed coverage {counts}")
    print(dict(counts), "CPU seconds", round(time.process_time()-start,3))


if __name__ == "__main__":
    main()
