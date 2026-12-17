"""Bound deletions from each listed row needed by a 2334 interior."""
def union_minimum(groups, chosen=0, cap=343):
    """Return min(cap, optimal final size of the union)."""
    if chosen.bit_count() >= cap:
        return cap
    if not groups:
        return chosen.bit_count()
    # Examine smaller unions first to reduce subsequent cutoffs.
    A = sorted((chosen | a for a in groups[0]), key=int.bit_count)
    for trial in A:
        if trial.bit_count() >= cap:
            break
        cap = union_minimum(groups[1:], trial, cap)
    return cap

rows=[list(map(int,line.split())) for line in open('support/optimal342.txt') if line.strip()]
assert len(rows)==16
primes=[p for p in range(2,344) if all(p%d for d in range(2,p))]
for miss in (1,3):
    bounds=[]
    for R in rows:
        # Subtract 2, putting the two interior terminal points at 0,2328.
        marks=(-2,0,2328,2332)
        options=[]
        for p in primes:
            classes=set(range(p))-{x%p for x in marks}
            if p==5:classes&={(miss-2)%5}
            assert classes
            masks=[0]*p
            for i,x in enumerate(R):masks[x%p]|=1<<i
            minimum=min(masks[r].bit_count() for r in classes)
            if minimum:options.append((minimum,p,[masks[r] for r in classes]))
        options.sort(reverse=True)
        bounds.append(union_minimum([A for m,p,A in options]))
    print('normalized missing class',miss,'per-row bounds',*bounds,'uniform',min(bounds))
    assert min(bounds)=={1:67,3:133}[miss]
