"""Adjustment through precision projections, in decimal arithmetic."""
from decimal import Decimal as D, localcontext, ROUND_CEILING
from math import erfc, sqrt, exp, pi


def upper(nu, half_chi):
    # Q(a+1,x) = Q(a,x) + x^a exp(-x)/Gamma(a+1).
    x = float(half_chi)
    if nu%2:
        a = 0.5
        val = erfc(sqrt(x))
        inc = 2*sqrt(x/pi)*exp(-x)
    else:
        a = 1
        val = exp(-x)
        inc = x*val
    while 2*a < nu:
        val += inc
        a += 1
        inc *= x/a
    return val


def inv(V, v):
    # Positive-definite Gauss-Jordan, with all pivot signs checked.
    n=len(V)
    a = [[val + (v if i==j else 0) for j,val in enumerate(row)]
          + [D(int(i==j)) for j in range(n)] for i,row in enumerate(V)]
    for col in range(n):
        pivot = a[col][col]
        assert pivot>0
        a[col]=[x/pivot for x in a[col]]
        p=a[col]
        for i,row in enumerate(a):
            mul=row[col]
            if i!=col and mul:
                a[i] = [x-mul*y for x,y in zip(row,p)]
    return [row[n:] for row in a]


def solve(data):
    obs = [(D(str(x)),D(str(s))) for x,s in data['obs']]
    n=len(obs)
    nu=n-1
    offset=obs[0][0]
    x=[val-offset for val,sig in obs]
    sig=[s for _,s in obs]
    V=[[s*s if i==j else D(0) for i,s in enumerate(sig)] for j in range(n)]
    for a,b,r in data['links']:
        i,j=a-1,b-1
        V[i][j]=V[j][i]=sig[i]*sig[j]*D(str(r))
    def dot(a,b):
        return sum(x*y for x,y in zip(a,b))
    def fit(v):
        prec=inv(V,v)
        h=[sum(row) for row in prec]
        H=sum(h)
        w=[z/H for z in h]
        m=dot(x,w)
        res=[a-m for a in x]
        Kx=[dot(row,res) for row in prec]
        Kii=[row[i]-w[i]*h[i] for i,row in enumerate(prec)]
        Q=dot(res,Kx)
        u=(1/H).sqrt()
        return Q,offset+m,u,w,res,Kx,Kii
    Q,m,u,w,res,Kx,Kii=fit(0)
    z=[v/s for v,s in zip(res,sig)]
    k=max(10,int((5*max(map(abs,z))).to_integral_value(rounding=ROUND_CEILING)))
    f=D(k)/10
    exQ=Q/(f*f)
    shifts=[-wi*ki/diag for wi,ki,diag in zip(w,Kx,Kii)]
    score=[ki/diag.sqrt() for ki,diag in zip(Kx,Kii)]
    tau=D(0)
    if Q>nu:
        # v >= sum(x^2)/nu forces min_t Q_A(t) <= nu by taking t = offset.
        lo,hi=D(0),dot(x,x)/nu
        for _ in range(110):
            mid=(lo+hi)/2
            if fit(mid)[0] > nu:
                lo=mid
            else:
                hi=mid
        tau=((lo+hi)/2).sqrt()
    q1,m1,u1,*_=fit(tau*tau)
    assert tau==0 or abs(q1-nu)<D('1e-21')
    return {'fit':[m,u],'weights':w,'residuals':z,'tenths':k,
            'expanded':[u*f,exQ,(exQ/nu).sqrt(),upper(nu,exQ/2)],
            'shift':shifts,'score':score,'floor':[tau,m1,u1]}


def answer(data):
    with localcontext() as ctx:
        ctx.prec=50
        return {k:list(map(float,v)) if isinstance(v,list) else v for k,v in solve(data).items()}


if __name__=='__main__':
    import json
    from pathlib import Path
    print(json.dumps(answer(json.loads(Path('input.json').read_text()))))
