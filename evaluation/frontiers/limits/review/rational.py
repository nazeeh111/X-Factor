"""Exact, independent interval check for a reversible four-state chain. No floating-point decisions."""
from fractions import Fraction as Q
from itertools import combinations, permutations

I = range(4)
PAIRS = list(combinations(I,2))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def matrix(weights, conductance):
    require(len(weights)==4 and len(conductance)==6 and all(type(x) is Q and x>0 for x in [*weights,*conductance]),
            "Expected positive rational inputs")
    require(all(a>b for a,b in zip(weights,weights[1:])),"Energy order")
    # L = -M^T in the column convention, acting on observables.
    L = [[Q(0)]*4 for _ in I]
    for (i,j),d in zip(PAIRS,conductance):
        L[i][j] = -d*weights[j]
        L[j][i] = -d*weights[i]
    for i in I:
        L[i][i] = -sum(L[i])
    require(all(weights[i]*L[i][j]==weights[j]*L[j][i] for i,j in PAIRS),"Detailed balance")
    return L


def margins(L, w):
    for i,j,k in combinations(I,3):
        a,b,c=-L[j][i],-L[k][i],-L[k][j]
        ratio=w[j]/w[i]
        kappa=(b+c)/(a*(1+ratio))
        m1=a*(1-ratio)-b*(1+w[k]/(2*w[i]))+c*(1+w[k]/(2*w[j]))
        m2=c-ratio*b
        selected=m1 if kappa>1 else m2 if kappa<1 else min(m1,m2)
        yield kappa,selected/max(a,b,c)


def determinant(L, drop=None):
    # Polynomial in t, det(tI-L), or the (0,drop) cofactor. Low degrees first.
    rows=[i for i in I if drop is None or i!=0]
    cols=[i for i in I if i!=drop]
    out=[Q(0)]*(len(rows)+1)
    for order in permutations(cols):
        sign=(-1)**(sum(order[i]>order[j] for i,j in combinations(range(len(order)),2))+(drop or 0))
        value=[Q(sign)]
        for i,j in zip(rows,order):
            value=[-L[i][j]*s+t for s,t in zip(value+[0],[0]+[v*(i==j) for v in value])]
        out=[a+b for a,b in zip(out,value)]
    return out


def interval(p, a, b):
    lo=hi=Q(0)
    for v in reversed(p):
        lo,hi=v+lo*(b if lo<0 else a),v+hi*(a if hi<0 else b)
    return lo,hi


def divide(x, y):
    require(y[0]*y[1]>0,"Denominator touches zero")
    corners=[a/b for a in x for b in y]
    return min(corners),max(corners)


def absolute(x):
    a,b=x
    return (a,b) if a>=0 else (-b,-a) if b<=0 else (Q(0),max(b,-a))


def coefficient(adjugate, weights, bracket):
    require(len(weights)==4 and all(type(x) is Q and x>0 for x in weights),"Initial law")
    dot=[sum(x*w for x,w in zip(column,weights))/sum(weights) for column in zip(*adjugate)]
    return divide(interval(dot,*bracket),interval(adjugate[0],*bracket))


def certificate(w,hot,cold,d,roots):
    """Check amplitudes for the supplied rational weights. The baseline supplies the thermal powers."""
    L=matrix(w,d)
    gap=list(margins(L,w))
    require(all(m>0 for _,m in gap),"A triplet has no strict violation")
    p=determinant(L)
    require(p[0]==0 and p[-1]==1,"Lost stationary eigenvalue")
    require(len(roots)==3,"All three modes required")
    last=0
    for a,b in roots:
        require(type(a) is Q and type(b) is Q and last<a<b,"Invalid mode order")
        require(interval(p,a,a)[0]*interval(p,b,b)[0]<0,"Root not bracketed")
        last=b
    # A quartic with the stationary root has exactly one simple root per bracket.
    a,b=roots[0]
    while b-a>Q(1,10**26):
        c=(a+b)/2
        value=interval(p,c,c)[0]
        if value==0:
            a=b=c
        elif value<0:
            a=c
        else:
            b=c
    adj=[determinant(L,k) for k in I]
    h,c=(coefficient(adj,z,(a,b)) for z in (hot,cold))
    ratio=divide(absolute(c),absolute(h))
    require(ratio[0]>1,"No certified reversal")
    return gap,h,c,(ratio[0]-1,ratio[1]-1)


def baseline():
    # Petkov, Hexagon 2611.00660v1, Proposition 4.
    def state(q):
        return [q**i for i in (0,1,13,150)]
    w=state(Q(19,21))
    h,c=state(Q(499,500)),state(Q(179,180))
    d=list(map(Q,"0.01646 2.504 2.648 29.12 2.928 3.044".split()))
    roots=[tuple(map(Q,s.split())) for s in ("1.2199282299 1.2199282300","6.1258309068 6.1258309069",
                                              "36.2712922745 36.2712922746")]
    gap,bh,bc,ratio=certificate(w,h,c,d,roots)
    lower=list(map(Q,"1.0425 0.0010231 0.0011358 0.0011986".split()))
    require(all(m>=bound for (_,m),bound in zip(gap,lower)),"Margin mismatch")
    for (lo,hi),a,b in ((bh,"-0.1759821412","-0.1759821409"),(bc,"-0.1781358067","-0.1781358064"),
                       (ratio,"0.0122379","0.0122380")):
        require(Q(a)<=lo<=hi<=Q(b),"Outside printed bracket")
    print("Branches",["high" if x>1 else "low" for x,_ in gap])
    print("Triplet margins",[round(float(m),10) for _,m in gap])
    print("Amplitudes and relative gap (hot denominator)",*[round(float(z[0]),12) for z in (bh,bc,ratio)])
    return w,h,c,d,roots


if __name__=="__main__":
    w,h,c,d,roots=baseline()
    for altered in ((w,c,h,d,roots), (w,h,c,d,roots[::-1]), (w,h,c,d,[*roots[:2],roots[1]]),
                    (w,h,c,d[:5],roots),(w,h,c,[Q(10)]*6,roots)):
        try:
            certificate(*altered)
        except ValueError:
            continue
        raise ValueError("Accepted an invalid control")
    print("Five controls rejected")
