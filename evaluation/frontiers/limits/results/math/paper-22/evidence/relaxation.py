"""Positive control for the weaker search using only primes through 47."""
P=set(map(int,open('support/engelsma.txt').read().split()))
T={x for x in P if x>=44}|{2378,2382,254,432,468,630,704}
assert len(T)==343 and max(T)-min(T)==2338 and len(P-T)==7
bad=[p for p in range(2,344) if all(p%i for i in range(2,p))
     and len({x%p for x in T})==p]
assert bad and bad[0]>47
print('weaker test passes, failed primes',bad)
