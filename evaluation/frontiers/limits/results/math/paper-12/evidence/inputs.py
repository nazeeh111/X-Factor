from pathlib import Path
def primes(n):
    return [p for p in range(2,n+1) if all(p%d for d in range(2,int(p**.5)+1))]
def check(values,k,D):
    assert len(values)==len(set(values))==k and sorted(values)==values
    assert values[0]==0 and values[-1]==D
    assert all(len({v%p for v in values})<p for p in primes(k))
def read(path):
    return [list(map(int,line.split())) for line in Path(path).read_text().splitlines() if line.strip()]
P,=read('support/engelsma.txt')
check(P,343,2340)
rows=read('support/optimal342.txt')
assert len(set(tuple(t) for t in rows))==len(rows)==16
for row in rows:
    check(row,342,2328)
    for D in (2334,2336,2338):
        assert any(len({v%p for v in row+[D]})==p for p in primes(343))
    assert len({v%5 for v in row+[2334]})==5
print('P and 16 rows checked, endpoints verified')
