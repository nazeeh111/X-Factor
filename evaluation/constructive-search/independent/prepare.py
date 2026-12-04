import itertools
import json
import sys
from pathlib import Path

case = Path.cwd()
rows = json.loads((case / 'instance.json').read_bytes())['rows']
forms = json.loads(Path('forms.json').read_bytes())
bs, weights = forms['forms'], forms['weight']
ids = json.loads(Path('witness.json').read_bytes())['certificate']['selected']
claim = 111804471471

def determinant(m):
    n = len(m)
    total = 0
    for perm in itertools.permutations(range(n)):
        inversions = sum(perm[i] > perm[j] for i in range(n) for j in range(i+1,n))
        term = (-1)**inversions
        for i, j in enumerate(perm):
            term *= m[i][j]
        total += term
    return total

def row_trace(v, b):
    return sum(x * y * b[i][j] for i, x in enumerate(v) for j,y in enumerate(v))

def gram(ids, t):
    return [[sum(rows[k][t][i] * rows[k][t][j] for k in ids) for j in range(6)] for i in range(6)]

def cutoffs(target):
    from decimal import Decimal, localcontext
    exact = []
    for b in bs:
        rad = 6**6 * determinant(b) * target
        with localcontext() as ctx:
            ctx.prec = 90
            u = int(Decimal(rad) ** (1/Decimal(6)))
        u += (u**6 < rad)
        assert (u-1)**6 < rad <= u**6
        exact.append(u)
    return exact + [sum(x*y for x,y in zip(weights,exact))]

def make_header():
    assert sorted(len(r) for r in rows) == [2]*80
    for b in bs:
        assert b == list(map(list,zip(*b)))
    leading = [[determinant([r[:k] for r in b[:k]]) for k in range(1,7)] for b in bs]
    assert all(n > 0 for seq in leading for n in seq)
    print('leading minors', leading)
    print('witness determinants', [determinant(gram(ids,t)) for t in range(2)])
    q = [[row_trace(r[t],bs[t]) for t in range(2)] for r in rows]
    for s in q:
        s.append(sum(x*y for x,y in zip(weights,s)))
    print('row trace range', [(min(s[j] for s in q),max(s[j] for s in q)) for j in range(3)])
    caps = [sum(sum(sorted(s[j] for s in q[g*20:(g+1)*20])[-4:]) for g in range(4)) for j in range(3)]
    print('full group caps', caps)
    print('thresholds at optimum', cutoffs(claim))
    print('thresholds supporting root bound', cutoffs(124405721322))
    with open('independent.in','w') as f:
        print(claim,*cutoffs(claim),file=f)
        for r, scores in zip(rows,q):
            print(*scores,*r[0],*r[1],file=f)

if __name__ == '__main__':
    make_header()
