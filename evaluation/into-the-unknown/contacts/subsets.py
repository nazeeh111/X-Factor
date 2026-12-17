"""Necessary inequalities for each subset, with exact signs in Q(sqrt(73))."""
import json
from pathlib import Path
import sys
from time import process_time,monotonic

sys.path.insert(0,str(Path(__file__).resolve().parent))
from support import HERE, LINKS, SCALE, bank, archive, exact, gram, primal, need


def add(*values):
    return sum(x for x,y in values),sum(y for x,y in values)


def times(a,b):
    x,y=a
    u,v=b
    return x*u+73*y*v,x*v+y*u


def negate(a):
    return -a[0],-a[1]


def nonnegative(a):
    x,y=a
    if x>=0:
        return y>=0 or x*x>=73*y*y
    return y>=0 and x*x<=73*y*y


def mult(a,b):
    return (add(times(a[0],b[0]),negate(times(a[1],b[1]))),
            add(times(a[0],b[1]),times(a[1],b[0])))


def psd(h):
    # The three edges wind around the Hermitian matrix in the same direction.
    d=[h[i][i][0] for i in range(3)]
    if not all(map(nonnegative,d)):
        return False
    e=[h[(i+1)%3][(i+2)%3] for i in range(3)]
    n=[add(times(x,x),times(y,y)) for x,y in e]
    for i in range(3):
        if not nonnegative(add(times(d[(i+1)%3],d[(i+2)%3]),negate(n[i]))):
            return False
    prod=mult(mult(*e[:2]),e[2])[0]
    return nonnegative(add(times(times(d[0],d[1]),d[2]),prod,prod,
                           *(negate(times(a,b)) for a,b in zip(d,n))))


def valid(base,terms,k,floors):
    # Floors are numerators over 3. Clear 54 * 5 * q^2 in the compressed test.
    c=19 if k==1 else 35
    def entry(i,j,part):
        b=base[i][j][part]
        p=[v[i][j][part] for v in terms]
        mean=3*b+5*sum(p)
        minimum=54*k*b+90*sum(a*x for a,x in zip(floors,p))
        return c*mean-minimum,mean
    return psd([[(entry(i,j,0),entry(i,j,1)) for j in range(3)] for i in range(3)])


def condition(mask,subset):
    # Only the rows forced to stay in this subset contribute their whole mass.
    shares=[]
    for i in range(3):
        if not subset>>i&1:
            shares.append(0)
        elif any(owner==i and mask>>bit&1 and not subset>>b&1
                 for bit,(b,owner) in enumerate(LINKS)):
            shares.append(1)
        else:
            shares.append(3)
    return subset.bit_count(),tuple(shares)


MASKS=sorted(range(64),key=int.bit_count)
TESTS={mask:[condition(mask,subset) for subset in (1,2,4,3,5,6)] for mask in MASKS}


def bound(row):
    base,S=exact.terms(*exact.from_rows(row))
    answers={}
    only=None
    for mask in MASKS:
        status=[]
        for k,floors in TESTS[mask]:
            if (k,floors) not in answers:
                answers[k,floors]=valid(base,S,k,floors)
            status.append(answers[k,floors])
        if only is None and all(status[:3]):
            only=mask.bit_count()
        if all(status):
            return only,mask.bit_count(),mask
    raise ValueError("Uniform rule excluded")


def controls():
    need(nonnegative((0,0)) and nonnegative((-8,1)) and not nonnegative((-9,1)),"Radical signs")
    need(nonnegative((9,-1)) and not nonnegative((8,-1)),"Radical cancellation")
    # Orthogonal coordinate rows with 0, 1 or 2 required transfers each.
    for i in range(27):
        sizes=[(i//(3**j))%3 for j in range(3)]
        row=archive.Matrix((3,8),tuple(complex((.5,2.,8.)[sizes[j]] if j==k else 0.)
                                     for j in range(3) for k in range(8)))
        need(bound(row)[1]==sum(sizes),"Orthogonal sharpness")
    # Every subset test can pass even when an extra link is necessary.
    for tail in (0,.125):
        row=archive.Matrix((3,8),tuple(complex(j+3 if k==0 else tail if k==j+1 else 0)
                                     for j in range(3) for k in range(8)))
        rank,data=gram(row)
        need(rank==(3 if tail else 1) and data is not None and bound(row)==(0,0,0),
             "Expected a missed one-link instance")
        need(primal(data,[0,0,0,0,SCALE//2,0])==1,"One transfer suffices")
    # Changing labels must transport the forced coefficients consistently.
    need(condition(63,3)==(2,(1,1,0)) and condition(0,3)==(2,(3,3,0)),"Full and empty support")
    need(condition(1,3)==(2,(3,3,0)) and condition(2,3)==(2,(1,3,0)),"Edge direction")


def table():
    start=monotonic(),process_time()
    controls()
    splits=archive.read(HERE/"proofs.json.gz")
    n=0
    counters=[[[0]*7 for _ in range(7)] for _ in range(2)]
    misses=[]
    for i,row in enumerate(bank()):
        if str(i) not in splits:
            continue
        item=splits[str(i)]
        n+=1
        optimum=sum(x>0 for x in item["split"])
        a,b,mask=bound(row)
        need(0<=a<=b<=optimum,"Lower bound above the witness")
        counters[0][a][optimum]+=1
        counters[1][b][optimum]+=1
        if b<optimum:
            misses.append([i,mask,b,optimum])
    need(n==419,"Incomplete proof archive")
    print("elapsed_s",monotonic()-start[0],"cpu_s",process_time()-start[1],file=sys.stderr)
    return dict(one=counters[0],all_subsets=counters[1],exact=[sum(t[i][i] for i in range(7)) for t in counters],
                failures=misses)


if __name__=="__main__":
    print(json.dumps(table(),sort_keys=True))
