"""Exact combinatorial coverage checks for the finite parameter partitions.
Only reader-regenerated numeric counts enter the comparisons.
"""
from pathlib import Path
from math import gcd,isqrt
from functools import lru_cache
import csv
# Count the fractions with denominator at most j in (0,1], using the
# identity sum_{i<=j} FareyCount(floor(j/i))=j*(j+1)/2 to avoid any
# dependence on a submitted totient implementation.
farey=[0]
for j in range(1,256):
    farey.append(j*(j+1)//2-sum(farey[j//i] for i in range(2,j+1)))
words=[1]
for n in range(1,256):words.append(words[-1]+farey[n])
def bands(Q):
    # One strip per threshold plus the initial strip on each slope interval.
    m=isqrt(4*Q-1)+1
    out=0
    for s in range(1,Q):
        for k in range(Q-s):
            if k>=2:
                if (k-1)*max(9,Q-1-m)>=6*(Q-1): continue
                if (k-1)*max(Q-k-1-m,0)**2>=8*Q*(s+1):continue
            j=(Q-k-1)//s
            out+=farey[j]*(j+1)
    return out
def thresholds(q):
    # Every nonintegral reduced slope visits J+1 tied indices over all
    # threshold numerators and omits one at each of its s tie classes.
    # Integral slope keeps every index. Summing first differences of
    # Farey cardinalities gives sum_{i<=J}FareyCount(i)+1.
    M=max(2,2*q//3-8)
    nmax=3 if q>=60 else 1+6*q//(M+6)
    kmax=9 if q>=60 else q-1
    return sum(words[(q-n)//k] for n in range(nmax+1)
                   for k in range(1,kmax+1) if q-n>=k)
@lru_cache(None)
def crossings(k):
    # At an interior crossing with any older family j, the abscissa
    # has reduced denominator at most k-1. Of the parallel chords
    # v=m-ku, there is at most one in 1-u<v<1.
    result=[]
    for t in range(2,k):
        for p in range(1,t):
            if gcd(p,t)>1:continue
            z=k*p%t
            if 0<z<p:result.append((p,t,1+k*p//t))
    return result
@lru_cache(None)
def chambers(N,minimum):
    # Parameters are u=1/gamma and v=1-x/gamma where x is the
    # fractional intercept. The domain for >=minimum rows is the
    # open wedge 1-u<v<1 and Nu+v>minimum. Start with one chamber.
    # Every chord plus each of its distinct strict interior crossings
    # increments the count by one. Exact floors are covered by limits.
    if N<minimum:return 0
    result=1
    for k in range(2,N+1):
        for m in range(2,k+1):
            # largest possible u on the chord is (m-1)/(k-1)
            result+=((N-k)*(m-1)>(minimum-m)*(k-1))
        result+=sum((N-k)*p>(minimum-m)*t for p,t,m in crossings(k))
    return result
def lengths(q,short=False):
    Q=q+1
    if short:return sum(chambers(n,2) for n in range(2,Q+1))
    if q>=70:return chambers(Q,Q-19)+chambers(Q-1,Q-19)
    return sum(chambers(n,2) for n in range(max(2,Q-7),Q+1))
def main():
    # The length cut K>=2 removes the single-start word. Check the
    # generic formula against direct chord counting independently.
    for n in range(2,71):assert chambers(n,2)==words[n]//2-1
    print('Length chamber counts at depths 4 to 6',[lengths(q,True) for q in range(4,7)])
    print('14 total',sum(lengths(q) for q in range(4,128)))
    print('17 total',sum(thresholds(q) for q in range(2,230)))
    print('19 total',sum(words[q+1]//2-3 for q in range(4,199)))
    print('04 total',sum(words[q+1]//2-3 for q in range(40,101)))
    B=[bands(Q) for Q in range(3,256)]
    print('06 total',sum(B),'20 total',sum(B[2:]))
    if not Path('runs').exists():return
    def rows(p,src):
        path=Path('runs')/('paper-'+p)/('paper-'+p+'_'+src+'_1.out')
        return [s.split() for s in path.read_text().splitlines() if s and s[0].isdigit()]
    for p,first,last in [('04',40,100),('19',4,198)]:
        actual=rows(p,'cover.cpp')
        assert [(int(z[0]),int(z[1])) for z in actual]==[(q,words[q+1]//2-3) for q in range(first,last+1)]
    assert [(int(r[0]),int(r[1])) for r in rows('14','finite.cpp') if len(r)==7]==[(q,lengths(q)) for q in range(4,128)]
    assert [(int(r[0]),int(r[2])) for r in rows('21','finite.cpp')]==[(q,lengths(q,True)) for q in range(4,16)]
    prev=0
    for q,line in enumerate(rows('17','finite.cpp'),2):
        assert int(line[0])==q and int(line[1])-prev==thresholds(q)
        prev=int(line[1])
    assert q==229
    for p,start in [('06',3),('20',5)]:
        path=Path('runs')/('paper-'+p)/('paper-'+p+'_verify.cpp_1.out')
        with path.open() as f:
            assert [(int(z['Q']),int(z['cells'])) for z in csv.DictReader(f)]==[(Q,B[Q-3]) for Q in range(start,256)]
    print('All per-depth counts match.')
if __name__=='__main__':main()
