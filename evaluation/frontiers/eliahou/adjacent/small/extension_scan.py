"""Exact checks for the supplemental k=5,6 result. Run with python3 -B."""
from collections import Counter
import json
from check import bits, semigroup, representatives


def pattern(m, k, b, v_count, b_count):
    if b in (2*m-1,3*m-1):
        assert b_count == 1 and (b != 3*m-1 or k == 6)
        return 'b_residue_minus_1'
    assert k == 6
    if b == 2*m-2:
        assert b_count == 1
        return 'b_residue_minus_2'
    if b == 2*m-7:
        assert v_count >= 2 and b_count == 1
        return 'v_plus_b_residue_minus_1'
    assert 2*b == 3*m-1 and b_count == 2
    return '2b_residue_minus_1'


def certificate(m,k,b,c,reps,mixed):
    M = c+m-1
    u,v = m+1,m+k
    active = {x:w for x,w in reps.items() if w <= M}
    rows = set()
    def d(x):
        return (M-active[x])//m
    def blocked(i,x):
        assert (i,x) not in rows
        rows.add((i,x))
        y = tuple(e + int(i == j) for j,e in enumerate(x))
        assert y not in active
        return d(x)
    family = {pattern(m,k,b,i,j) for h,i,j in mixed}
    assert len(family) == 1
    key = family.pop()
    assert len({j for h,i,j in mixed}) == 1
    if key == 'b_residue_minus_2':
        assert all(h <= 1 for h,i,j in mixed)
        budget = 0
        unpaid = 0
        for i,j in {(i,j) for h,i,j in mixed}:
            top = int((1,i,j) in active)
            assert all((h,i,j) in mixed for h in range(top+1))
            budget += (1+top)*d((top,i,j))
            if d((top,i,j)) == 0:
                unpaid += 1+top
        assert unpaid <= 3
        if len(mixed) == 1:
            budget += blocked(2,(2,0,0))
        else:
            budget += blocked(2,(2,0,0)) + blocked(2,(3,0,0))
    else:
        assert all(h == 0 for h,i,j in mixed)
        budget = sum(blocked(0,x) for x in mixed)
        unpaid = sum(d(x) == 0 for x in mixed)
        assert unpaid <= 1
        if (1,0,1) not in active:
            budget += blocked(2,(1,0,0))
        else:
            assert key in ('v_plus_b_residue_minus_1','2b_residue_minus_1')
            i = 1 if key == 'v_plus_b_residue_minus_1' else 2
            budget += blocked(i,(1,0,1))
    assert budget >= len(mixed)
    return key,unpaid


def run(limit=64):
    counts = {}
    for k in (5,6):
        total = Counter()
        positive = Counter()
        max_mixed = max_unpaid = 0
        example = {}
        for m in range(k+1,limit+1):
            bound = m*(m-1)
            u,v = m+1,m+k
            holes = ((1<<bound)-1) ^ semigroup((m,u,v),bound)
            for b in bits(holes & ~((1<<(v+1))-1)):
                table = semigroup((m,u,v,b),bound+m)
                choices = ((1<<bound)-1) & ~table & ~((1<<b)-1)
                if not choices:
                    continue
                reps = {x:w for w,d,x in representatives(m,[u,v,b]).values()}
                mixed = {}
                for (h,i,j),w in reps.items():
                    carry = w//m - (h*u//m + i*v//m + j*b//m)
                    assert carry in (0,1)
                    if carry:
                        assert i and j and h < m
                        pattern(m,k,b,i,j)
                        mixed[h,i,j] = w
                for gap in bits(choices):
                    c = gap+1
                    q = (c+m-1)//m
                    rho = q*m-c
                    L = (table & ((1<<c)-1)).bit_count()
                    D = ((table >> c) & ((1<<m)-1)).bit_count()
                    E = 4*L-q*D+rho
                    assert E >= 0
                    total['all'] += 1
                    total['negative_E'] += E<0
                    total['conductor_gt_400'] += c>400
                    curr = {x for x,w in mixed.items() if w < c+m}
                    if not curr:
                        continue
                    name, unpaid = certificate(m,k,b,c,reps,curr)
                    total['mixed'] += 1
                    positive[name] += 1
                    max_mixed = max(max_mixed,len(curr))
                    max_unpaid = max(max_unpaid,unpaid)
                    if name not in example or example[name]['unpaid'] < unpaid:
                        example[name] = dict(m=m,b=b,c=c,L=L,D=D,E=E,mixed=len(curr),unpaid=unpaid)
        counts[k] = dict(total=total,patterns=positive,examples=example,
                         max_mixed=max_mixed,max_unpaid=max_unpaid)
    return dict(m_max=limit,by_k=counts)


if __name__ == '__main__':
    print(json.dumps(run(),sort_keys=True,indent=2))
