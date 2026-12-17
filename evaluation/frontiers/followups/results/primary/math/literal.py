"""Definition-level oracle. Form every left element and every positive pair sum."""
from itertools import combinations_with_replacement
from math import gcd
def direct(m,a,b,c):
    if not 2<=m<a<b<c:return None
    left={0}
    for g in (m,a,b):
        left.update([v+k*g for v in left for k in range(1,(c-1-v)//g+1)])
    if c-1 in left:return None
    positives=left-{0}
    sums={x+y for x,y in combinations_with_replacement(positives,2)}
    if positives-sums!={m,a,b}:return None
    q=1+(c-1)//m
    L=len(left)
    D=sum(c<=s<c+m for s in sums)
    return (L,D,q,3*L-q*D+q*m-c)
def diagram(m,a,b,c):
    # Dijkstra-free residue minima, with lexicographic tie choices.
    reps={}
    for w in range(c+m):
        for j in range(w//b+1):
            r=w-j*b
            if r%a==0:reps.setdefault(w%m,(w,r//a,j))
    return reps
def main():
    for case in [(4,8,9,15),(5,6,11,15),(7,9,16,18),(5,6,7,11),(8,11,13,13),(13,19,21,53)]:
        assert direct(*case) is None
    for case in [(19,26,27,90),(7,11,12,18),(6,8,10,14),(51,56,58,412),(13,19,21,51),(91,97,136,454),(200,206,414,1798),(100,106,138,502),(6401,6407,12827,25603),(10000,10006,20013,90000),(102,108,222,509)]:
        print(case,'L D q E',direct(*case))
    assert direct(19,26,27,90)==(23,15,5,-1)
    assert direct(7,11,12,18)==(5,6,3,0)
    assert diagram(7,11,12,18)[17%7]==(24,0,2)
    print('13 boundary',sorted(diagram(7,11,12,18).values()))
    for d in range(1,7):
        # Outside every supplied sufficient condition. Deliberately place
        # a candidate representative at the final point of the right block.
        m,a,b=100,100+d,157
        c=2*a+2*b-m+1
        answer=direct(m,a,b,c)
        assert answer is not None
        L,D,q,E=answer
        assert q>=4 and L>12 and c>400 and c-L>100 and 3*L<c
        assert 3*a<c+m and b<c+m-a and (q-1)*b>=c
        assert diagram(m,a,b,c)[(c-1)%m]==(c+m-1,2,2)
        print('Boundary outside supplied tests',m,a,b,c,'L D q E',answer,'last representative',c+m-1)
    for d in range(1,7):
        raw=n=shared=aligned=eq=SL=SD=SE=badResidue=0
        att=set(); maxq=0; witness=None
        for c in range(1,81):
            for b in range(3,c):
                for a in range(d+2,b):
                    m=a-d
                    raw+=1
                    ans=direct(m,a,b,c)
                    if ans is None:continue
                    L,D,q,E=ans
                    assert E>=0
                    att.add(c);maxq=max(maxq,q)
                    n+=1;eq+=E==0
                    shared+=gcd(m,a,b)>1;aligned+=c%m==0
                    SL+=L;SD+=D;SE+=E
                    # Test whether any rightmost predecessor residue occurs.
                    H={x*a+y*b for y in range((c+m-1)//b+1) for x in range((c+m-1-y*b)//a+1)}
                    if c+m-1 in H:
                        badResidue+=1
                        if witness is None:witness=(m,a,b,c)
                    wmin={}
                    for w in H:wmin[w%m]=min(wmin.get(w%m,w),w)
                    assert len(wmin)==D
                    assert sum((c-w+m-1)//m for w in wmin.values())==L
        print('d',d,'raw',raw,'admissible',n,'aligned',aligned,'gcd>1',shared,'zeros',eq,'sums',SL,SD,SE,'maxq',maxq,'minc',min(att),'holes',sorted(set(range(min(att),81))-att),'boundary count',badResidue,'first',witness)
if __name__=='__main__':main()
