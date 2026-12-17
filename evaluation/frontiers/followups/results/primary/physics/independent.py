"""Standalone reviewer check. Reads only support/observations.json and one case.json.

Use exact small-block cofactor inversion and a uniform covariance minorant.
All reported decimals are floors with one final unit giving a strict upper bound.
"""
import hashlib
import json
from fractions import Fraction as F
from itertools import permutations
from math import prod, isqrt
from pathlib import Path


def dot(a, b):
    assert len(a) == len(b)
    return sum((v*w for v,w in zip(a,b)), F(0))


def submatrix(a, ii):
    return [[a[i][k] for k in ii] for i in ii]


def det(a):
    # Direct permutation sum on components of size at most five.
    n=len(a)
    assert 0 <= n <= 5 and all(len(r)==n for r in a)
    total=F(0)
    for p in permutations(range(n)):
        parity = sum(p[i]>p[k] for i in range(n) for k in range(i+1,n))
        total += (-1)**parity * prod(a[i][p[i]] for i in range(n))
    return total


def invert(a):
    n=len(a)
    assert a == [list(row) for row in zip(*a)]
    inv = [[F(0)]*n for _ in range(n)]
    unvisited = set(range(n))
    while unvisited:
        block = {min(unvisited)}
        for _ in range(n):
            block |= {k for i in block for k in range(n) if a[i][k]}
        assert len(block)<=5 and block<=unvisited
        unvisited -= block
        group = sorted(block)
        B = submatrix(a,group)
        for k in range(1,len(group)+1):
            d = det(submatrix(B,range(k)))
            assert d>0
        for row,i in enumerate(group):
            for col,k in enumerate(group):
                complement = [[a[c][e] for e in group if e!=i] for c in group if c!=k]
                inv[i][k]=(-1)**(row+col)*det(complement)/d
    assert all(dot(a[i],inv[k]) == int(i==k) for i in range(n) for k in range(n))
    return inv


def q(v,p):
    return dot(v,[dot(row,v) for row in p])


def fit(v,cov):
    p=invert(cov)
    w=[sum(row) for row in p]
    a=sum(w)
    m=dot(w,v)/a
    e=[vi-m for vi in v]
    assert a>0 and dot(w,e)==0
    return a,m,q(e,p)


def value(f,m):
    w,u,s=f
    return s+w*(m-u)**2


def tail_square(qa,total,nu=15):
    # Conditional Gamma(2) survival for the numerator chi-square, then
    # expectation over the independent denominator via its Laplace transform.
    x=(total-qa)/qa
    assert x>=0 and qa>0
    return (1+F(nu+2,2)*x)**2/(1+x)**(nu+2)


def floor(v, root=False, places=30):
    scale=10**places
    if root:
        val=isqrt(v.numerator*scale**2//v.denominator)
        assert F(val,scale)**2 <= v < F(val+1,scale)**2
    else:
        val=v.numerator*scale//v.denominator
        assert F(val,scale)<=v<F(val+1,scale)
    return ('-' if val<0 else '') + str(abs(val)//scale)+'.'+str(abs(val)%scale).zfill(places)


def display(loss,qa,df=15):
    f=F(df,4)*(loss-qa)/qa
    p2=tail_square(qa,loss,df)
    return dict(q=floor(loss),increment=floor(loss-qa),f=floor(f),p=floor(p2,True),
                p2_minus_cut=floor(p2-F(1,400),places=35))


def read():
    buf=Path('support/observations.json').read_bytes()
    assert hashlib.sha256(buf).hexdigest() == 'bb4a9608904146a2c553e6bbcc6672e58855489022fe8a580b6f6be03de2c337'
    d=json.loads(buf,parse_float=str)
    x,sig=map(list,zip(*d['archive']['obs']))
    y=d['current_estimates']
    j=d['apparatus_id']-1
    assert (len(x),len(y),j,sig[j],x[j])==(16,4,1,160,6675540)
    assert sig[4:6]==[77,78]
    sy=[F(a*b,10000000) for a,b in zip(y,d['relative_uncertainty_tenths_ppm'])]
    assert sy==list(map(F,['154.8284944','202.2228363','250.2238875','626.6544204']))
    rows={frozenset((i-1,k-1)):F(v) for i,k,v in d['archive']['links']}
    assert len(rows)==3 and all(j not in e for e in rows)
    def correlation(i,k):
        if i>=len(x) and k>=len(x):
            return F(d['correlation_hundredths'][i-len(x)][k-len(x)],100)
        return rows.get(frozenset((i,k)),F(i==k))
    sd=list(map(F,sig))+sy
    rho=[[correlation(i,k) for k in range(20)] for i in range(20)]
    assert all(row[i]==1 and sum(map(abs,row))<2 for i,row in enumerate(rho))
    V=[[sd[i]*sd[k]*r for k,r in enumerate(row)] for i,row in enumerate(rho)]
    return x,y,j,sd,V


def diagonal_bound(R,old,new,s,X):
    """For any R < alpha < 1/R, independent of b, use the smaller covariance
       diag(S_rest, (1-R*alpha)*s^2, (1-R/alpha)*T).
       Its fitted loss bounds every joint fitted loss in the closed ball.
       Bisection just picks one rational alpha. Its convergence is immaterial.
    """
    def one(alpha):
        assert 0<R<alpha<1/R
        a0=old[0]
        a1=1/(s*s*(1-R*alpha))
        a2=new[0]/(1-R/alpha)
        mean=(a0*old[1]+a1*X+a2*new[1])/(a0+a1+a2)
        square=((X-mean)/s)**2
        current=value(new,mean)
        cost=value(old,mean)+square/(1-R*alpha)+current/(1-R/alpha)
        sign=square*(alpha-R)**2-current*(1-R*alpha)**2
        return sign,mean,cost
    l,h=F(3,4),F(5,4)
    assert one(l)[0]<0<one(h)[0]
    for _ in range(68):
        mid=(l+h)/2
        if one(mid)[0]<0:
            l=mid
        else:
            h=mid
    _,m,cost=one(mid)
    return mid,m,cost


def main():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    x,y,j,sd,V=read()
    s,X=sd[j],x[j]
    other=[k for k in range(16) if k!=j]
    T=submatrix(V,range(16,20))
    archive=fit(x,submatrix(V,range(16)))
    old=fit([x[i] for i in other], submatrix(V,other))
    new=fit(y,T)
    M=max(y)
    qa=archive[-1]
    targ=F(1,400)
    pinv=invert(T)
    result=dict(archive=[floor(k) for k in archive],old=[floor(k) for k in old],
                new=[floor(k) for k in new])
    # Slope, coercivity and location inequalities for the optional analytic claims.
    assert new[2]>25 and new[1]<M<old[1]<archive[1]<X and 0<X-M<10*s
    assert archive[0]*(archive[1]-M)>F('0.19') and value(new,M)<36
    assert (s*new[0]*(M-new[1]))**2 < F('0.6')**2*value(new,M)
    assert (s*new[0]*(X-new[1]))**2 - value(new,X)>26
    assert (s*new[0]*(X-new[1]))**2 > F('1.061')**2*value(new,X)
    assert value(old,X)>1265
    # Boundary and negative controls independent of any witness.
    edge=[s*row[0]/sd[16] for row in T]
    assert q(edge,pinv)==s*s
    assert det([[s*s]+edge]+[[v]+r for v,r in zip(edge,T)])==0
    assert q([F(101,100)*v for v in edge],pinv)>s*s
    def evaluate(name,b,expect):
        mat=[row[:] for row in V]
        for i,val in enumerate(b,16):
            mat[i][j]=mat[j][i]=val
        r2=q(b,pinv)/(s*s)
        assert 0<=r2<1
        assert (1-r2)*s*s*det(T)==det(submatrix(mat,[j,16,17,18,19]))
        _,mean,cost=fit(x+y,mat)
        p2=tail_square(qa,cost)
        assert (p2 < targ) if expect else (p2 > targ)
        result[name]=dict(**display(cost,qa),r=floor(r2,True),mu=floor(mean),
                          corr=[floor(k/(s*u)) for k,u in zip(b,sd[16:])])
        return r2,mean,cost,p2
    _,_,z0,p0=evaluate('zero',[F(0)]*4,False)
    assert F('.4863055977')**2 < p0 < F('.4863055978')**2
    # Rational bracketing of the critical joint score, independent of case data.
    l,h=qa,2*qa
    assert tail_square(qa,l)>targ>tail_square(qa,h)
    for _ in range(120):
        q0=(l+h)/2
        if tail_square(qa,q0)>targ:
            l=q0
        else:
            h=q0
    assert tail_square(qa,l)>targ>tail_square(qa,h)
    assert floor(l)==floor(h)
    result['critical_Q']=floor(l)
    assert floor(F(15,4)*(l/qa-1))==floor(F(15,4)*(h/qa-1))
    result['critical_F']=floor(F(15,4)*(l/qa-1))
    assert floor(l-qa)==floor(h-qa)
    result['critical_increment']=floor(l-qa)
    case=json.loads(Path('case.json').read_bytes())
    R,U,m=[F(case[v]) for v in ['lo','hi','trial']]
    b=list(map(F,case['b']))
    assert len(b)==4 and 0<R<U<1 and U-R<F('0.0001')
    result['width']=floor(U-R)
    alpha,mu,cap=diagonal_bound(R,old,new,s,X)
    assert R<alpha and alpha*R<1 and cap<l and tail_square(qa,cap)>targ
    result['matrix_bound']=dict(alpha=str(alpha),mu=floor(mu),**display(cap,qa))
    # Independently evaluate the paper's stated trial argument and compare
    # a rational upper surrogate against the exact envelope by squaring.
    def envelope_gap(r,t,limit):
        c=(X-t)/s
        n=value(new,t)
        d=(limit-value(old,t))*(1-r*r)-c*c-n
        assert 0<=r<1 and d>0
        margin=d*d-4*r*r*c*c*n
        assert margin>0
        return d,margin
    C=value(new,m)
    a=(X-m)/s
    assert a>0 and value(archive,m)==value(old,m)+a*a
    kind=case['type']
    if kind=='cut':
        cap=F(case['limit'])
    else:
        N=F(case['root'])
        assert N>0 and N*N>C
        def bound(r):
            if kind=='new':
                return value(archive,m)+(N+r*a)**2/(1-r*r)
            if kind=='old':
                return value(old,m)+C+(a+r*N)**2/(1-r*r)
            assert kind=='cross'
            return value(old,m)+(a*a+C+2*r*a*N)/(1-r*r)
        cap=bound(R)
    d,margin=envelope_gap(R,m,cap)
    assert cap<l and tail_square(qa,cap)>targ
    result['submitted_bound']=display(cap,qa)
    r2,mw,qw,pw=evaluate('witness',b,True)
    assert R*R<r2<U*U and qw>h and M<mw<X
    result['upper_radius_squared_slack']=floor(U*U-r2,places=35)
    controls=case['control']
    if 'integer' in controls:
        integer=list(map(F,[7432,2920,19397,7503]))
        rI,_,qi,pi=evaluate('integer',integer,True)
        assert R**2<rI<F('.507219')**2 and pi<F('.049999')**2 and qi-qa>F('159.44445')
    if 'omit' in controls:
        ids=other+list(range(16,20))
        reduced=fit([(x+y)[i] for i in ids],submatrix(V,ids))
        result['omitting_apparatus']=display(reduced[-1],old[-1],14)
        assert F('.3822864894')**2<tail_square(old[-1],reduced[-1],14)<F('.3822864895')**2
    if 'flip' in controls:
        rf,_,_,pf=evaluate('flip',[-v for v in b],False)
        assert rf==r2 and F('.9266075')**2<pf<F('.9266076')**2
    if 'flipint' in controls:
        rf,_,_,pf=evaluate('flipint',[-v for v in integer],False)
        assert rf==rI and F('.9266095')**2<pf<F('.9266096')**2
    if 'miss' in controls:
        miss=integer.copy()
        miss[2]-=1
        rm,_,_,pm=evaluate('minus_one',miss,False)
        assert rm<R*R and pm>F('.050007')**2
    if 'four' in controls:
        e=list(map(F,['7431.8792','2919.7196','19396.8406','7503.3118']))
        evaluate('four_decimal',e,False)
    if 'slope' in controls:
        assert old[0]*(M-old[1])+new[0]*(M-new[1])<F('-.11')
        assert U*U*s*s*new[0]<1
        assert qw>F('355.12136586904')+F('3.8e-11')
    if 'perturb' in controls:
        assert F('6.816571179840475')**2<C
        evaluate('shortened',[k*F('.9999999999999983') for k in b],False)
    if 'three' in controls:
        assert value(old,M)+value(new,M)+((X-M)/s+R*5)**2/(1-R**2)>388
        assert bound(U)<356 and M<m<X
    if 'coarse' in controls:
        small=F('355.121')
        g,e=envelope_gap(F('.50721'),F(6674266),small)
        assert g>55 and e>F('.113') and tail_square(qa,small)>F('.05000033')**2
    if 'contact' in controls:
        assert d>55 and margin>F('1.7e-14') and tail_square(qa,cap)-targ>F('1.09e-20')
        assert U*U-r2>F('1.34e-19') and targ-pw>F('5.5e-21')
        envelope_gap(U,m,cap+F('1e-15'))
        assert archive[0]*F('.000002')**2>F('1e-15') and M<m-F('.000002')<m+F('.000002')<X
    if 'short' in controls:
        envelope_gap(F('.507214'),F('6674266.24'),qa+F('159.442611'))
        assert value(new,F('6674266.24'))<F('6.816558734')**2
    if 'simple' in controls:
        small=bound(F('.50721'))
        assert tail_square(qa,small)>F('.05000165')**2
        result['simple']=display(small,qa)
    if 'half' in controls:
        assert tail_square(qa,bound(F(1,2)))>F('.053')**2
        result['half']=display(bound(F(1,2)),qa)
    print(json.dumps(result,sort_keys=True))


if __name__=='__main__':
    main()
