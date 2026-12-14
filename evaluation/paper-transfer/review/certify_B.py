"""Exact covariance checks using contrasts against a reference and deleted fits."""
from fractions import Fraction as F
from decimal import Decimal as D, localcontext
from math import sqrt
import json
from pathlib import Path


def dot(x,y):
    return sum(a*b for a,b in zip(x,y))


def ldl(a):
    # Exact LDL^T elimination.
    n=len(a)
    t=[list(map(F,row)) for row in a]
    diag=[]
    for j in range(n):
        p=t[j][j]
        assert p>0
        diag.append(p)
        for i in range(j+1,n):
            r=t[i][j]/p
            for k in range(j+1,i+1):
                t[i][k]-=r*t[k][j]
        for i in range(j+1,n):
            t[i][j]/=p
    def solve(v):
        y=list(map(F,v))
        for i in range(n):
            y[i]-=dot(t[i][:i],y[:i])
        z=[a/b for a,b in zip(y,diag)]
        for i in reversed(range(n)):
            z[i]-=sum(z[j]*t[j][i] for j in range(i+1,n))
        return z
    return diag,solve


def fit(x,v):
    # Write an estimate as x0 + coefficients dot (x[1:] - x0).
    n=len(x)
    ids=range(1,n)
    d=[x[i]-x[0] for i in ids]
    c=[v[i][0]-v[0][0] for i in ids]
    mat=[[v[i][j]-v[0][j]-c[i-1] for j in ids] for i in ids]
    _,solve=ldl(mat)
    w=solve([-a for a in c])
    weights=[1-sum(w)]+w
    m=dot(x,weights)
    var=v[0][0]+dot(c,w)
    chi=dot(d,solve(d))
    return weights,m,var,chi


def complement(chi,nu):
    # Direct lower incomplete gamma series at a positive half integer.
    assert nu%2==1
    pi=D('3.14159265358979323846264338327950288419716939937510')
    x=D(chi.numerator)/D(chi.denominator)/2
    a=D(nu)/2
    gamma=pi.sqrt()
    for k in range(1,nu+1,2):
        gamma*=D(k)/2
    term=total=D(1)
    k=0
    while term>D('1e-46'):
        k+=1
        term*=x/(a+k)
        total+=term
    return 1-x**a * (-x).exp() * total / gamma


def check(data,pred):
    x,s=map(list,zip(*data['obs']))
    n=len(x)
    ids=list(range(n))
    V=[[F(s[i]**2 if i==j else 0) for j in ids] for i in ids]
    for i,j,r in data['links']:
        V[i-1][j-1]=V[j-1][i-1]=s[i-1]*s[j-1]*F(str(r))
    pivots,_=ldl(V)
    w,m,var,chi=fit(x,V)
    assert sum(w)==1
    assert all(dot(row,w)==var for row in V)
    sig=sqrt(var)
    z=[(xi-m)/si for xi,si in zip(x,s)]
    k=pred['tenths']
    mx=max(map(abs,z))
    assert k>=10 and mx*5<=k and (k==10 or k-1<mx*5)
    expanded=chi*F(100,k*k)
    with localcontext() as ctx:
        ctx.prec=50
        tail=float(complement(expanded,n-1))
    est={'weights':w,'fit':[m,sig],'residuals':z,'shift':[],'score':[],
         'expanded':[k*sig/10,expanded,sqrt(expanded/(n-1)),tail]}
    naive=[]
    for i in ids:
        keep=[j for j in ids if j!=i]
        Vsub=[[V[j][l] for l in keep] for j in keep]
        xsub=[x[j] for j in keep]
        _,deleted,vmean,_=fit(xsub,Vsub)
        row=[V[i][j] for j in keep]
        _,solve=ldl(Vsub)
        beta=solve(row)
        forecast=deleted+dot(beta,[val-deleted for val in xsub])
        variance=V[i][i]-dot(row,beta)+(1-sum(beta))**2*vmean
        assert variance>0
        est['shift'].append(deleted-m)
        est['score'].append(float(x[i]-forecast)/sqrt(variance))
        naive.append(float(x[i]-deleted)/sqrt(V[i][i]+vmean))
    tau=F(str(pred['floor'][0]))
    eps=F(1,10**9)
    def inflated(val):
        return [[y+(val**2 if i==j else 0) for j,y in enumerate(row)]
                for i,row in enumerate(V)]
    if tau==0:
        assert chi<=n-1
    else:
        assert fit(x,inflated(tau-eps))[-1]>n-1>fit(x,inflated(tau+eps))[-1]
    _,mf,vf,_=fit(x,inflated(tau))
    est['floor']=[tau,mf,sqrt(vf)]
    for key,vals in est.items():
        error=max(abs(float(u)-y) for u,y in zip(vals,pred[key]))
        assert error<1e-8,(key,error)
    assert abs(tail-pred['expanded'][3])<1e-15
    return {'min_standardized_pivot':min(float(z)/a**2 for z,a in zip(pivots,s)),
            'max_nominal_residual':float(mx),'weight_signs':[i+1 for i,v in enumerate(w) if v<0],
            'tail':tail,'naive_scores':naive}


if __name__=='__main__':
    import time
    start=time.process_time()
    results={}
    expected=json.loads(Path('predictions.json').read_text())['B']
    for name,pred in expected.items():
        info=json.loads(Path('../paper-private/cases/B/'+name+'.json').read_bytes())
        checked=check(info,pred)
        results[name]=checked
        print(name,{k:v for k,v in checked.items() if k!='naive_scores'},flush=True)
    Path('control-deleted.json').write_text(json.dumps(results,indent=2))
    print('Exact adjustment controls CPU',time.process_time()-start)
