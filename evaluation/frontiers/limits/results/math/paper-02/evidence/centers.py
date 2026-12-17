from starting import primes, P, rows
# In half-units, reflect if needed. All published examples are sieved
# at small odd primes by a common integer center.
def aligned(X, u):
    return all((x//2+u)%q != 0 for q in primes if 3<=q<=53 for x in X)
assert aligned([2340-x for x in P],158)
for X in rows:
    V=[2328-x for x in X]
    if not aligned(X,163):
        assert aligned(V,163)
        X=V
    # Convert to positive coordinates on the same number line as the record.
    ref={158+(2340-x)//2 for x in P}
    A={163+x//2 for x in X}
    assert len(ref&A)==330
print('Common sieve through 53 and overlap 330 verified on all sixteen rows')
