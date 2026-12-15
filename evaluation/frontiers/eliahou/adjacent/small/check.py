"""Independent verification from finite initial segments of numerical semigroups.

Usage: python3 check.py > checks.json
Requires only Python 3.10+ and its standard library. Distinct exponent vectors are
selected by residue shortest paths, independently of the initial segment counts.
"""
from collections import Counter
from heapq import heappop, heappush
from math import gcd
import json


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask -= bit


def semigroup(gens, bound):
    """Add all multiples of each generator using the binary expansion."""
    mask = 1
    crop = (1 << bound) - 1
    for g in gens:
        assert g > 0
        while g < bound:
            mask = (mask | (mask << g)) & crop
            g *= 2
    return mask


def direct(left, c):
    assert 1 < left < (1 << (c - 1)) and left & 1
    positive = left ^ 1
    m = (positive & -positive).bit_length() - 1
    sums = 0
    for x in bits(positive):
        sums |= positive << x
    assert (sums & ((1 << c) - 1)) & ~left == 0
    prim = tuple(bits(positive & ~sums))
    right = tuple(c + r for r in bits(((1 << m) - 1) & ~(sums >> c)))
    q = (c + m - 1) // m
    rho, L, P, D = q * m - c, left.bit_count(), len(prim), m - len(right)
    E, W = P * L - q * D + rho, (P + len(right)) * L - c
    assert W - E == len(right) * (L - q)
    return prim, right, dict(m=m,c=c,q=q,rho=rho,P=P,L=L,D=D,E=E,W=W)


def coverage(m, a):
    if not a:
        return [], None
    d = [x % m for x in a]
    assert 0 not in d and len(set(d)) == len(d)
    # Reachability by closure, with no weight cutoff.
    reach, todo = {0}, [0]
    while todo:
        r = todo.pop()
        for delta in d:
            new = (r + delta) % m
            if new not in reach:
                reach.add(new)
                todo.append(new)
    assert reach == set(range(0, m, gcd(m, *a)))
    # Raw (ordinary integer) residue sums. h=4 also represents no cheap word.
    h = [0] + [4] * (m - 1)
    for r in range(1, m):
        for i, delta in enumerate(d):
            if delta <= r:
                h[r] = min(h[r], h[r - delta] + a[i] // m)
    js = [j for j in range(len(d)) if all(i == j or
          all(h[r] <= 3 for r in reach if r < delta) for i, delta in enumerate(d))]
    limit = sorted(d)[-2] if len(d) > 1 else 0
    failed = min((r for r in reach if r < limit and h[r] > 3), default=None)
    assert bool(js) == (failed is None)
    if js:
        assert d.index(max(d)) in js
    return js, failed


def representatives(m, a, break_ties=True):
    """Lexicographically ordered shortest paths in the residue graph."""
    zero = (0,) * len(a)
    start = (0, 0, zero)
    best, queue = {0: start}, [(start, 0)]
    while queue:
        key, r = heappop(queue)
        if key != best[r]:
            continue
        w, d, v = key
        for i, x in enumerate(a):
            t = (r + x) % m
            z = v[:i] + (v[i] + 1,) + v[i+1:]
            cand = (w+x, d + (x % m if break_ties else 0), z)
            if t not in best or cand < best[t]:
                best[t] = cand
                heappush(queue, (cand, t))
    return best


def verify(left, c, verbose=False):
    prim, right, stats = direct(left, c)
    m, *a = prim
    n = len(a)
    q, rho, L, D, E = (stats[x] for x in ('q','rho','L','D','E'))
    target1 = n == 3 and a[0] == m + 1 and 2 <= a[1]-m <= 4
    js, failed = coverage(m,a)
    assert not target1 or js
    assert not js or E >= 0
    # Verify the passage between the concrete monoid and left generators.
    table = semigroup(prim, c + m)
    assert table & ((1 << c)-1) == left
    assert tuple(c+r for r in bits(((1<<m)-1) & ~(table >> c))) == right
    allreps = representatives(m,a)
    assert len(allreps) * gcd(*prim) == m
    reps = {r:(w,v) for r,(w,d,v) in allreps.items() if w < c + m}
    assert len(reps) == D
    assert L == sum(q-(w+rho)//m for w,v in reps.values())
    weights = {v:w for w,v in reps.values()}
    assert len(weights) == D
    carry = 0
    for r, (w,v) in reps.items():
        assert sum(x*y for x,y in zip(v,a)) == w and w % m == r
        for i, x in enumerate(v):
            if x:
                z = v[:i] + (x-1,) + v[i+1:]
                assert weights[z] == w - a[i]
                for j in js:
                    assert i == j or r >= a[i] % m
        loss = w//m - sum((x*y)//m for x,y in zip(v,a))
        assert loss >= 0
        carry += loss
    assert not js or carry == 0
    slack = 0
    for i, x in enumerate(a):
        tops = {}
        for v in weights:
            k = v[:i] + v[i+1:]
            tops[k] = max(v[i], tops.get(k,0))
        total = 0
        for v,w in weights.items():
            u = tops[v[:i]+v[i+1:]] - v[i]
            z = v[:i]+(u,)+v[i+1:]
            reflected = weights[z]
            assert (reflected+rho)//m + (v[i]*x)//m <= q
            total += (v[i]*x)//m
        assert L >= total
        slack += L - total
    correction = rho - sum(r+rho >= m for r in reps)
    assert correction == sum(x < q*m for x in right)
    assert E == slack + correction - carry
    if verbose:
        stats.update(generators=prim, target1=target1, exceptions=[a[j] for j in js],
                     first_missing=failed, slack=slack, mixed_carries=carry,
                     right_below_qm=correction, PL_minus_c=len(prim)*L-c)
        layers = [set(x for x in bits(left) if (x+rho)//m == i) for i in range(q)]
        stats['true_grading'] = all({x+y for x in layers[i] for y in layers[j]} == layers[i+j]
                                    for i in range(1,q) for j in range(1,q-i))
    return stats, target1, bool(js)


def canonical(c, x=1, mask=1, forced=0):
    """All closed subsets below c with 0, at least one positive and no c-1."""
    if forced & (1 << (c-1)):
        return
    if x == c-1:
        if mask != 1:
            yield mask
        return
    if not (forced >> x) & 1:
        yield from canonical(c,x+1,mask,forced)
    more = mask | (1<<x)
    yield from canonical(c,x+1,more,forced | ((more-1)<<x))


def exhaustive(bound=22):
    count = Counter()
    by_conductor = {}
    for c in range(3,bound+1):
        size = 0
        for left in canonical(c):
            size += 1
            stats, t1, t2 = verify(left,c)
            count['all'] += 1
            count['target1'] += t1
            count['target2'] += t2
            count['target2_P_gt_4'] += t2 and stats['P'] > 4
            count['target2_q_gt_3'] += t2 and stats['q'] > 3
            count['target2_E_zero'] += t2 and stats['E'] == 0
            count['target2_E_negative'] += t2 and stats['E'] < 0
        by_conductor[str(c)] = size
    return dict(bound=bound, by_conductor=by_conductor, counts=dict(count))


def case(gens, c):
    left = semigroup(gens,c)
    assert direct(left,c)[0] == gens
    return verify(left,c,True)[0]


def run():
    cases = {}
    for t in (6,7,25):
        m, c = 16*t, t*(16*t-1)
        z = case((m,m+1,m+4,2*m-1), c)
        s = t//2
        assert z['D'] == 4*t-2+s and z['L'] == 2*t*t-4*t+4+s*(t-s-1)
        cases[f'four_q{t}'] = z
    for h,t in ((3,7),(9,14)):
        m = (h+2)**2*t
        z = case((m, *(2*m+i for i in range(1,h+1)),3*m-1), t*(m-1))
        assert z['P'] == h+2 and z['exceptions'] and z['PL_minus_c'] < 0
        cases[f'many_P{h+2}_q{t}'] = z
    cases['scaled'] = case((192,194,200,382),1140)
    cases['zero_with_positive_rho'] = case((5,7),24)
    cases['outside_k5'] = case((96,97,101,191),570)
    cases['negative_three'] = case((14,22,23),56)
    cases['negative_four'] = case((100,170,172,175),600)
    cases['negative_mplus7'] = case((19,26,27),90)
    assert [cases[k]['E'] for k in ('negative_three','negative_four','negative_mplus7')] == [-1,-8,-1]
    m, a = 96, [97,100,191]
    ties = {}
    for mode in (True,False):
        w,_,v = representatives(m,a,mode)[3]
        ties['raw_then_lex' if mode else 'lex_only'] = dict(weight=w,vector=v,
            raw=sum(x*(y%m) for x,y in zip(v,a)),carry=w//m-sum(x*y//m for x,y in zip(v,a)))
    assert ties['lex_only']['carry']==1 and ties['raw_then_lex']['carry']==0
    assert semigroup((96,97,100,191),576) >> 575  # c=576 is not canonical.
    return dict(cases=cases,tie_at_residue_3=ties, exhaustive=exhaustive())


if __name__ == '__main__':
    print(json.dumps(run(),sort_keys=True,indent=2))
