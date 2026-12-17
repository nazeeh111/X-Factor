"""Independent integer audit of the masks in paper-15. No input files."""
from itertools import combinations
from time import process_time, monotonic


def unpack(mask):
    return {i for i in range(128) if mask >> i & 1}


def neighbours(s, x):
    return {y for y in s if (x ^ y).bit_count() == 1}


def counts(s, dim=7):
    return [sum(x < (x ^ (1 << i)) and x ^ (1 << i) in s for x in s)
            for i in range(dim)]


def linear(s):
    """A repeated root on a new edge means a cycle."""
    parents = {x: x for x in s}
    degrees = dict.fromkeys(s, 0)
    def root(x):
        while x != parents[x]:
            x = parents[x]
        return x
    for x, y in combinations(s, 2):
        if (x ^ y).bit_count() != 1:
            continue
        degrees[x] += 1
        degrees[y] += 1
        u, v = root(x), root(y)
        if u == v or max(degrees[x], degrees[y]) > 2:
            return False
        parents[u] = v
    return True


def faces(a, dim=4):
    """Direct submask scan, using the original vertex labels and no recursion."""
    maxima, work = [], 0
    for k in range(1 << (7 - dim)):
        outside = {x for x in range(128) if x >> dim == k} - a
        best = 0
        for r in range(len(outside) + 1):
            for sub in combinations(outside, r):
                work += 1
                if linear(sub):
                    best = max(best, sum(counts(set(sub), dim)))
        maxima.append(best)
    return maxima, work


def deficit(a, u, t):
    return sum(max(0, t - x - y) for x, y in zip(counts(a), counts(u)))


def audit():
    a = unpack(10838310072977746069 | (1614938036881687906 << 64))
    j = {24, 40, 48, 57, 58, 60, 70, 98, 100, 103, 110, 118}
    c = set(range(128)) - a
    iso = {x for x in a if not neighbours(a, x)}
    assert len(a) == 58 and linear(a)
    assert counts(a) == [0,2,4,4,5,15,15]
    assert len(iso) == 3 and len(iso - j) == 1
    assert j <= a and len(j) == 12 and not sum(counts(j))
    assert all(len(neighbours(a, x)) <= 1 for x in j)
    n = set().union(*(neighbours(c,x) for x in j))
    assert len(n) == 34
    assert deficit(a,c-n,12) == 25
    print("A",len(a),counts(a),"isolates",sorted(iso),"N",len(n),"post-J deficit",deficit(a,c-n,12))
    e, b, h = sum(counts(a)), 114-len(a), 64-len(a)
    parity_caps = [sum(min(2,len(neighbours(c,x))) for x in c if x.bit_count()%2==p) for p in [0,1]]
    for t, f in [(12,44),(13,49)]:
        assert 0 <= f <= min(b-1,b-(t+1)//2) and e<=48
        assert 2*e + t <= 2*len(a) and 2*f + t <= 2*b
        assert e + f + t >= 101 and e + f >= 7*t
        assert len(iso) <= t + 2 and sum(len(neighbours(a,x))<2 for x in a) >= t
        for r in range(2,8):
            for subset in combinations(counts(a),r):
                s = sum(subset)
                assert (r-1)*t <= 2*s+r*h
                if r in (3,4):
                    assert (r-1)*t <= 3*s+2*h
        assert deficit(a,c,t) <= t
        assert min(parity_caps) + t >= f
        print("pre-J width",t,"opposite edges",f,"complement deficit",deficit(a,c,t),"parity caps",parity_caps)
    caps, work = faces(a)
    rhs = sum(counts(a)[:4])+sum(caps)
    assert rhs == 33 and 3*12 > rhs and 3*13 > rhs
    print("direct submasks",work,"caps",caps,"sum",sum(caps),"3t <=",rhs)
    # Supplied positive control with a genuine nonzero least direction.
    p = unpack(0x1be4e41be41b1be4e41b1be41be4e403)
    q = unpack(0xe41b1be41be4c4131be4c413e40b2918)
    full = p | {128 + x for x in q}
    assert len(full)==118 and linear(full) and sum(counts(full,8))==89
    assert min(counts(full,8)) == len(p & q) == 1
    for r in [3,4]:
        caps,work=faces(p,r)
        assert sum(counts(q)[:r]) <= len(p&q)+sum(caps)
        print("positive Q8 width 1, dimension",r,"submasks",work,"passes")
    assert not linear({0,1,2,3}) and not linear({0,1,2,4})


if __name__ == "__main__":
    start, cpu = monotonic(), process_time()
    audit()
    print("wall seconds %.4f, CPU seconds %.4f" % (monotonic()-start, process_time()-cpu))
