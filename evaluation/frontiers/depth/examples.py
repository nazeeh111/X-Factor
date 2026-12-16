"""Small direct controls without the ideal, cuts or network flow."""
from math import comb


def counts(generators, c):
    """Take the generated monoid below c, then add all integers at least c."""
    m = generators[0]
    if not (0<m and list(generators)==sorted(set(generators)) and generators[-1]<c):
        raise ValueError("Bad generators")
    # All terms of any two-term decomposition below c+m are smaller than c.
    # Every decomposable value has a generator as its first summand.
    sums = {0}
    reached_twice = set()
    layer = set(generators)
    while layer:
        sums.update(layer)
        layer = {x+g for x in layer for g in generators if x+g<c+m}
        reached_twice.update(layer)
    if (c-1 in sums or reached_twice.intersection(generators)):
        raise ValueError("Earlier conductor or redundant generator")
    q = (c+m-1)//m
    left = sum(x<c for x in sums)
    right = sum(x>=c for x in reached_twice)
    return q,left,right,len(generators)*left-q*right+q*m-c


if __name__=="__main__":
    for q in range(2,25):
        # Base q+1 digits ensure distinct offsets, with room for a unit shift.
        u = q+1
        m = u**3
        g = (m,m+1,m+u,m+u*u)
        for rho in (0,1):
            r = counts(g,q*m-rho)
            if r!=(q,comb(q+3,4),comb(q+3,3),rho):
                raise ValueError((g,r))
    print("Matched equality and one-unit offset controls for depths 2 through 24.")
    tests = [
        ((13,14,17,19),26,(2,5,10,0)),
        ((200,306,307,310),800,(4,19,20,-4)),  # The adjacent generator is missing.
        # These two cases have a carry before degree q. The first also misses the path bound.
        ((9489,9490,9516,10218),227736,(24,16780,2628,4048)),
        ((16041,16042,16068,16770),384984,(24,17548,2919,136)),
        ((100003,100004,122227,140007),2350061,(24,9147,1243,56767)),
        ((100003,100004,100028,100603),2400072,(24,17550,2924,24)),
        ((100003,100004,100028,100627),2400072,(24,17550,2925,0)),
        ((120000,120001,180000,200000),2880000,(24,1524,138,2784)),
        ((120000,120001,180000,200000),2840000,(24,1481,136,42660)),
    ]
    for g,c,expected in tests:
        record = counts(g,c)
        if record!=expected:
            raise ValueError((g,c,record,expected))
        print(g,c,record)
    # This tempting input fails the conductor test. In fact c-1 already
    # equals 16m + 2(m+1) + 5(m+20000) with m=100003.
    try:
        counts((100003,100004,120003,140003),2400072)
    except ValueError as exc:
        if "Earlier conductor" not in str(exc):
            raise
    else:
        raise ValueError("Accepted a false conductor")
    print("Rejected the false conductor.")
