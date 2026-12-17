"""Independent checks of the sign criterion. Run with Python 3.10+ and assertions enabled."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations_with_replacement
from math import comb
from time import process_time


def extend(mask, g, cap):
    """Adjoin all nonnegative multiples of g to a bitset, truncated at cap."""
    while g < cap.bit_length():
        mask |= (mask << g) & cap
        g *= 2
    return mask


def semigroups(c, m, delta, mask, start):
    # The next left primitive must be a gap of this partial monoid.
    yield m, c, delta, mask
    for g in range(start, c - 1):
        if not ((mask >> g) & 1):
            nxt = extend(mask, g, (1 << c) - 1)
            if nxt.bit_length() < c:  # preserve the gap c-1
                yield from semigroups(c, m, delta + (g - m,), nxt, g + 1)


def residues(delta, r, m):
    if comb(len(delta) + r, r) > m:
        return False
    return len({sum(v) % m for v in combinations_with_replacement((0,) + delta, r)}) == comb(len(delta) + r, r)


def check(m, c, delta, left, D):
    q = (c + m - 1) // m
    rho = m * q - c
    d = len(delta)
    a, b = delta[0], delta[-1]
    s, t = (m - rho - 1) // b + 1, (m - 1) // b + 1
    H = lambda r: comb(r + d - 1, d)
    M = d * H(s) + H(t) - H(q)
    L = left.bit_count()
    E = (d + 1) * L - q * D + rho
    assert left.bit_length() < c
    if M >= 0:
        full = rho == 0 and q * b < m and residues(delta, q, m)
        extra = (M == 0 and rho == H(t) - H(s) and s * a >= m - rho and
                 t * a >= m and (q - 1) * b + rho < 2 * m and residues(delta, q - 1, m))
        assert E >= 0 and (E == 0) == (full or extra), (m, c, delta, E)
        if extra:
            assert a > 1 and (s == t or (d == 1 and t == s + 1))
        if a == 1:
            assert (E == 0) == full
    return M, L, D, E


def exhaust(limit):
    counts = Counter()
    maxq = maxd = 0
    for c in range(4, limit + 1):
        for m in range(2, c - 2):
            initial = extend(1, m, (1 << c) - 1)
            if initial.bit_length() == c:
                continue
            for _, _, delta, left in semigroups(c, m, (), initial, m + 1):
                if not delta:
                    continue
                # Count threshold decomposables directly from sums of positive left elements.
                sums = 0
                for i in range(m, c - 1):
                    if (left >> i) & 1:
                        sums |= (left - 1) << i
                D = ((sums >> c) & ((1 << m) - 1)).bit_count()
                M, L, D, E = check(m, c, delta, left, D)
                maxq, maxd = max(maxq, (c - 1) // m + 1), max(maxd, len(delta))
                counts['all'] += 1
                counts['M>=0'] += M >= 0
                counts['M=0'] += M == 0
                counts['E=0,M>=0'] += E == 0 and M >= 0
                counts['adjacent,M>=0'] += delta[0] == 1 and M >= 0
                counts['b>=m'] += delta[-1] >= m
    print('conductors through', limit, 'max q,d', maxq, maxd, dict(counts))


def example(m, c, delta):
    cap = (1 << (c + m)) - 1
    mask = 1
    for g in (m,) + tuple(m + x for x in delta):
        assert g < c and not (mask >> g) & 1
        mask = extend(mask, g, cap)
    data = check(m, c, delta, mask & ((1 << c) - 1), (mask >> c).bit_count())
    print(m, c, delta, 'M,L,D,E', data)
    return data


def path_checks():
    m, c, delta = 9489, 227736, (1, 27, 729)
    q = c // m
    best = {}
    for word in combinations_with_replacement((0,) + delta, q):
        x = tuple(word.count(a) for a in delta)
        w = sum(x) * m + sum(word)
        if w < c + m:
            best[w % m] = min(best.get(w % m, (c + m, ())), (w, x))
    score = 0
    for n in range(q):
        z = n * delta[-1]
        assert best[z % m][1] == (0, 0, n)
        score += comb(n + 2, 2) * (3 * q - 4 * n - 4 * (z // m))
    assert score == -360
    m, c, delta, q = 1000, 11360, (1, 120, 121), 12

    @lru_cache(None)
    def value(x):
        z, n = sum(a * b for a, b in zip(x, delta)), sum(x)
        p = (z + q * m - c) // m
        if n + p > q:
            return 0
        # Use unnormalized path values and original transition probabilities.
        total = comb(n + 2, 2) * (3 * q - 4 * n - 3 * p - z // m)
        for j, count in enumerate(x):
            y = x[:j] + (count + 1,) + x[j + 1:]
            total += Fraction(count + 1, n + 3) * min(0, value(y))
        return total

    assert value((0, 0, 0)) == Fraction(-8, 11)
    assert all(value(x) < 0 for x in [(0, 0, 1), (0, 0, 2), (1, 0, 2)])
    assert value((1, 0, 1)) > 0
    print('path score', score, 'adaptive score', value((0, 0, 0)))


def boundaries():
    H = lambda r: comb(r + 2, 3)
    print('d=3, M=0 through q=64', [(q, s, t) for q in range(2, 65)
          for t in range(1, q) for s in range(1, t + 1) if 3 * H(s) + H(t) == H(q)])
    s = 1
    for q in range(3, 1000001):
        while 4 * H(s) < H(q):
            s += 1
        assert 4 * H(s) != H(q), (q, s)
    print('d=3, no diagonal M=0 for 3 <= q <= 1000000')
    for d in range(1, 6):
        inverse = {comb(q + d - 1, d): q for q in range(3, 2001)}
        pairs = [(inverse[v], s, t) for s in range(1, 1999) for t in [s, s + 1]
                 if (v := d * comb(s + d - 1, d) + comb(t + d - 1, d)) in inverse
                 and s + 2 <= inverse[v]]
        print('d', d, 'boundary triples through 2000 with t in {s,s+1}', len(pairs), pairs[:7])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    start = process_time()
    exhaust(34)
    for args in [(16041, 384984, (1, 27, 729)), (1000, 9000, (205, 206)),
                 (9489, 227736, (1, 27, 729)), (1000, 11360, (1, 120, 121)),
                 (3, 8, (2,)), (7, 28, (4,)), (3, 14, (5,)),
                 (1000, 13360, (1, 2, 80)), (16041, 384984, (1, 3, 4, 729)),
                 (100000, 500000, (35001, 35005, 35025, 35125, 35625)),
                 (14, 56, (8, 9))]:
        example(*args)
    path_checks()
    boundaries()
    print('all assertions passed, CPU seconds', round(process_time() - start, 3))
