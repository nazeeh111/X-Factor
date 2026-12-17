"""Boundary tests using actual monoids and direct optimization over small ideals."""
from collections import Counter
from functools import lru_cache
from itertools import combinations
import json
from math import comb
import time


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def generate(gens, end):
    # Exact truncated generating series by powers-of-two shifts.
    bits = 1
    mask = (1 << end) - 1
    for g in gens:
        jump = g
        while jump < end:
            bits |= (bits << jump) & mask
            jump *= 2
    return bits


def ordinary(gens, c, pair_check=False):
    m = gens[0]
    require(tuple(sorted(set(gens))) == gens and gens[-1] < c, "generators")
    bits = generate(gens, c+m)
    if bits >> (c-1) & 1:
        raise ValueError("earlier conductor")
    require(all(not (generate(gens[:j], g+1) >> g) for j, g in enumerate(gens)),
            "redundant primitive")
    left = bits & ((1 << c)-1)
    right = bits >> c
    if pair_check:
        nonzero = remaining = left-1
        pairs = 0
        while remaining:
            shift = (remaining & -remaining).bit_length()-1
            pairs |= nonzero << shift
            remaining &= remaining-1
        require(right == (pairs >> c) & ((1 << m)-1), "wrong sumset")
    q = (c+m-1)//m
    return (left.bit_count(), right.bit_count(),
            4*left.bit_count()-q*right.bit_count()+q*m-c)


def audit(gens, c, pair_check=False, expected=None):
    m, u, a, b = gens
    require(u == m+1, "adjacency")
    L, D, E = ordinary(gens, c, pair_check)
    if expected is not None:
        require((L, D, E) == expected, (gens, c, expected, (L, D, E)))
    q = (c+m-1)//m
    rho = q*m-c
    # Independently enumerate all potential triples. Take the minimum
    # by weight then lexicographic order in each occupied residue.
    seen, offsets = {}, set()
    for k in range(q+1):
        for j in range(q+1-k):
            for i in range(q+1-j-k):
                w = i*u+j*a+k*b
                offsets.add(w-(i+j+k)*m)
                if w >= c+m:
                    continue
                r = w % m
                word = (w, i, j, k)
                if r not in seen or seen[r] > word:
                    seen[r] = word
    words = {word[1:] for word in seen.values()}
    flags = Counter(cases=1, equality=(E == 0), earlier_residue_range=
                    (min(a % m, b % m) <= 12), large=(a >= 2*m or b >= 3*m),
                    shifted=(rho > 0), last_window_position=bool(seen.get((c-1) % m)))
    T = W = left = 0
    for r, (w, i, j, k) in seen.items():
        require(not i or (i-1, j, k) in words, "i predecessor")
        require(not j or (i, j-1, k) in words, "j predecessor")
        require(not k or (i, j, k-1) in words, "k predecessor")
        F, G = (j*a+k*b+rho)//m, (j*a+k*b)//m
        require(i+F == (w+rho)//m <= q and i+G == w//m, "unexpected carry")
        if r == (c-1) % m:
            require(w == c+m-1, "wrong last gap")
        T += F-G
        W += 3*q-4*i-3*F-G
        left += q-F-i
    require((L, D, E) == (left, len(seen), rho-T+W) and 0 <= T <= rho, "reduction")
    full = comb(q+3, 3)
    require(E >= 0 and (E == 0) ==
            (rho == 0 and q*(b-m) < m and len(offsets) == full), (gens, c, E))
    if a >= 2*m or b >= 3*m:
        require(E > 0, "large-generator lemma")
    else:
        require(W >= 0 and (W == 0) == (len(words) == full), "sharp ideal")
    return flags


def small():
    totals = Counter()
    for m in range(4, 13):
        end = m*(m-1)
        base = (m, m+1)
        used = generate(base, end)
        gaps = [a for a in range(m+2, end) if not (used >> a & 1)]
        for a, b in combinations(gaps, 2):
            if generate((*base, a), b+1) >> b:
                continue
            gens = (*base, a, b)
            bits = generate(gens, end)
            for c in range(b+2, min(24*m, end)+1):
                if not bits >> (c-1) & 1:
                    totals.update(audit(gens, c, pair_check=True))
    return dict(totals)


def boundary():
    totals = Counter()
    for q in range(2, 25):
        t = q+1
        left, right = comb(q+3, 4), comb(q+3, 3)
        for d, rho in ((-1,0),(0,0),(1,0),(1,1),(2,1)):
            m = q*t*t+d
            gens = (m, m+1, m+t, m+t*t)
            hit = d <= rho
            totals.update(audit(gens, q*m-rho, expected=(left, right-hit, rho+q*hit)))
        # A collision between one copy of b and q copies of a.
        m = q*q*t+1
        gens = (m, m+1, m+t, m+q*t)
        totals.update(audit(gens, q*m, expected=(left, right-1, q)))
        if q >= 3:
            # Last gap would be (q-1)m. This cannot be the conductor.
            try:
                ordinary(gens, (q-1)*m+1)
            except ValueError as exc:
                require(str(exc) == "earlier conductor", exc)
            else:
                raise ValueError("accepted false conductor")
            totals["rejected_conductor"] += 1
            totals.update(audit(gens, (q-1)*m+q+1))
            m = 6*q*q
            for x, y in ((9,10),(9,13),(13,15),(9,19)):
                if y >= 6*q-2:
                    continue
                # Many coincident floor walls, also with nonzero shift.
                gens = (m, m+1, x*m//6, y*m//6)
                for rho in (0, m//3):
                    totals.update(audit(gens, q*m-rho))
    require(ordinary((200, 306, 307, 310), 800, True) == (19, 20, -4),
            "negative control")
    return dict(totals, negative_control=1)


def ideal_count(q, table):
    # h[k,j] counts i in the ideal. Heights are nonincreasing along
    # j and k. Aggregate all ideals by their last row, keeping the
    # minimum price, multiplicity of that minimum, and total count.
    @lru_cache(None)
    def layers(k, top):
        if k > q:
            return 0, 1, 1
        least, ties, count = None, 0, 0

        def row(j, prefix, subtotal):
            nonlocal least, ties, count
            if j+k > q:
                rest, ways, diagrams = layers(k+1, prefix[:-1])
                value = subtotal+rest
                count += diagrams
                if least is None or least > value:
                    least, ties = value, ways
                elif least == value:
                    ties += ways
                return
            F, G = table[k][j]
            limit = min(q+1-F, top[j], prefix[-1] if prefix else q+1)
            for h in range(int(j == k == 0), limit+1):
                column = h*(3*q-3*F-G-2*(h-1))
                row(j+1, (*prefix, h), subtotal+column)
        row(0, (), 0)
        return least, ties, count

    result = layers(0, (q+1,)*(q+1))
    layers.cache_clear()
    return result


def grid():
    records = []
    for q in range(1, 5):
        tables, samples, walls = set(), 0, 0
        for m in range(2, 10):
            for a in range(m+1, 2*m):
                for b in range(a+1, 3*m):
                    for rho in range(m):
                        samples += 1
                        def pair(j, k):
                            x = j*a+k*b
                            return min(q+1, (x+rho)//m), min(q+1, x//m)
                        tab = tuple(tuple(pair(j, k) for j in range(q+1-k))
                                    for k in range(q+1))
                        tables.add(tab)
                        walls += any((j or k) and ((j*a+k*b) % m == 0 or
                                     (j*a+k*b+rho) % m == 0)
                                     for k in range(q+1) for j in range(q+1-k))
        ideals = zeros = 0
        for tab in tables:
            best, ways, size = ideal_count(q, tab)
            require(best >= 0 and (best == 0) == (tab[q][0][0] == q) and
                    (best or ways == 1), (q, tab, best, ways))
            ideals += size
            zeros += ways if not best else 0
        records.append(dict(q=q, samples=samples, walls=walls, tables=len(tables),
                            ideals=ideals, zero_ideals=zeros))
    return records


if __name__ == "__main__":
    for test in (boundary, small, grid):
        wall, cpu = time.monotonic(), time.process_time()
        result = test()
        print(json.dumps(dict(phase=test.__name__, result=result,
                              cpu=round(time.process_time()-cpu, 6),
                              elapsed=round(time.monotonic()-wall, 6)), sort_keys=True),
              flush=True)
