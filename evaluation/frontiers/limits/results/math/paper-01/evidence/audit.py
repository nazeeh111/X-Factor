"""Bit-mask check for a smaller radius, using only the record and H(343) >= 2334."""
import sys

K = int(sys.argv[1]) if len(sys.argv) > 1 else 13
assert 0 <= K <= 60
P = tuple(map(int, open("support/engelsma.txt").read().split()))
assert len(set(P)) == 343 and min(P) == 0 and max(P) == 2340
assert tuple(sorted(set(P))) == P
ps = [p for p in range(2,344) if all(p % j for j in range(2,p))]
assert all(len({x % p for x in P}) < p for p in ps)
calls = windows = 0
def exclude(C, k):
    global calls
    calls += 1
    while k < len(classes):
        if all(C & x for x in classes[k]):
            for x in classes[k]:
                U = C & ~x
                if U.bit_count() >= 343 and (U & mask).bit_count() >= 343-K:
                    exclude(U, k+1)
            return
        k += 1
    raise AssertionError(("surviving pool", a, [a+2*i for i in range(N) if C & (1 << i)]))
for d in (2334,2336,2338):
    N = d//2+1
    every = [tuple(sum(1 << i for i in range(j, N, p)) for j in range(1,p) if j != (N-1)%p)
             for p in ps[1:]]
    for a in range(P[342-K]-d, P[K]+1, 2):
        mask = sum(1 << ((x-a)//2) for x in P if a <= x <= a+d)
        # Both endpoints must remain. Filter all prime classes that already
        # require too many record entries, without using either terminal gap.
        classes = []
        for row in every:
            good = [x for x in row if (mask & ~x).bit_count() >= 343-K]
            if not good:
                break
            classes.append(good)
        else:
            windows += 1
            exclude((1 << N)-1,0)
print("complete",K,windows,calls)
