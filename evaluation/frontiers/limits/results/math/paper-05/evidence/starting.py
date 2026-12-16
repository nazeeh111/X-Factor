from pathlib import Path
from collections import Counter
primes=[p for p in range(2,344) if all(p%i for i in range(2,p))]
P=tuple(map(int,Path('support/engelsma.txt').read_text().split()))
rows=[tuple(map(int,row.split())) for row in Path('support/optimal342.txt').read_text().splitlines()]
def check(S,k,D):
    assert len(S)==len(set(S))==k and S==tuple(sorted(S)) and S[0]==0 and S[-1]==D
    for p in primes:
        assert len({x%p for x in S})<p
if __name__=='__main__':
    check(P,343,2340)
    assert len(rows)==len(set(rows))==16
    for S in rows:
        check(S,342,2328)
        assert tuple(2328-x for x in S[::-1]) in rows
        for d in [2334,2336,2338]:
            assert any(len({x%p for x in S+(d,)})==p for p in primes)
            if d==2334: assert len({x%5 for x in S+(d,)})==5
    print('checked 1 + 16 rows and their endpoint restrictions')
    A=set(range(1171))
    for p in primes[1:]:
        H=Counter((x//2)%p for x in P)
        missing=set(range(p))-H.keys()
        if len(missing)==1:
            A={x for x in A if x%p not in missing}
        print(p,len(missing),min(H.values()),sorted(H.values())[:6],len(A),list(missing)[:4])
    print('extra',A-set(x//2 for x in P))
