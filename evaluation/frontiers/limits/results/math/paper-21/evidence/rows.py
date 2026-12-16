"""Check inputs and search near the 342-point rows, using Python integer masks."""
from pathlib import Path
from sys import argv

def read(name, n, d, rows):
    data = []
    for line in Path('support', name + '.txt').read_text().splitlines():
        t = tuple(map(int, line.split()))
        if not t:
            continue
        assert t == tuple(sorted(set(t))) and len(t) == n and t[0] == 0 and t[-1] == d
        assert all(len({x % p for x in t}) < p for p in primes)
        data.append(tuple(x // 2 for x in t))
    assert len(data) == len(set(data)) == rows
    return data

primes = [p for p in range(2,344) if all(p % j for j in range(2,p))]
record, = read('engelsma', 343, 2340, 1)
rows = read('optimal342', 342, 2328, 16)
print('Verified record and all supplied 342-point rows against',len(primes),'primes', flush=True)

def domain(t,R):
    lo, hi = t[-1-R]-1169, t[R]
    possible = set(range(lo, hi+1170))
    forced = []
    for p in primes[1:]:
        counts = [0]*p
        for b in t:
            counts[b % p] += 1
        if sum(c<=R for c in counts)==1:
            hole=counts.index(0)
            forced.append(p)
            possible.difference_update(range(lo+(hole-lo)%p,hi+1170,p))
    return lo, hi, sorted(possible), forced

for radius in [13,15,17,19]:
    a,b,vals,f = domain(record,radius)
    print('record radius, bounds, extras, minima, forced primes:',radius,a,b,len(vals)-343,sum(x<=b for x in vals),f,flush=True)

def check(t,R):
    a,b,xs,forced = domain(t,R)
    bits = {x:1<<i for i,x in enumerate(xs)}
    old = sum(bits[x] for x in t)
    # Omit an entire prime if an absent class in the entire pool suffices.
    families = []
    for p in primes[1:]:
        if p in forced:
            continue
        masks = [0]*p
        for x,v in bits.items():
            masks[x % p] |= v
        if 0 in masks:
            continue
        masks = [mask for mask in masks if (mask & old).bit_count() <= R]
        masks.sort(key=lambda z:(z&old).bit_count())
        families.append(masks)
    nodes = 0
    def rec(left, U, index):
        nonlocal nodes
        nodes += 1
        if U.bit_count()<343 or (U&old).bit_count()<342-R:
            return False
        for j in range(index,len(families)):
            masks = families[j]
            if any(U & mask == 0 for mask in masks):
                continue
            for mask in masks:
                if not mask & left and rec(left, U & ~mask, j+1):
                    return True
            return False
        print('unresolved:',[x for x in xs if U & bits[x]],flush=True)
        return True
    starts = 0
    for x in xs:
        if x>b:
            break
        W = sum(v for y,v in bits.items() if x<=y<=x+1169)
        starts += 1
        if rec(bits[x], W, 0):
            raise RuntimeError('surviving window')
    return starts,nodes

if len(argv)>1:
    radius = int(argv[1])
    totals = [0,0]
    for i,t in enumerate(rows,1):
        starts,nodes=check(t,radius)
        print('row',i,'minima',starts,'nodes',nodes,flush=True)
        totals[0]+=starts
        totals[1]+=nodes
    print('ALL ROWS EXCLUDED',radius,*totals)
