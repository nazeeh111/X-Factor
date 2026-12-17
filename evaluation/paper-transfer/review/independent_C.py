"""Curvature modes, truncated powers, exact moments and a reciprocal eigenproblem."""
from math import comb
from fractions import Fraction as F
from decimal import Decimal as D, localcontext


def trial(p):
    if p == 'cubic':
        return [(F(j,5),[comb(k,i)*F(-j,5)**(k-i) for i in range(k+1)])
                for j in range(5) for k in (2,3)]
    return [(F(0),[0,0]+[F((-1)**(k-i)*comb(k,i)*comb(k+i,i),(i+1)*(i+2))
                        for i in range(k+1)]) for k in range(p-1)]


def assembly(t, h, p):
    basis=trial(p)
    forms=[]
    for deriv,weight in [(2,[F(1),-3*t,3*t*t,-t**3]),
                         (1,[h+(1-h*t)/2-t/3,-h,(h*t-1)/2,t/3]),
                         (0,[F(1),-t])]:
        def diff(coeff):
            for k in range(deriv):
                coeff=[i*x for i,x in enumerate(coeff) if i>0]
            return coeff
        polys=[(l,diff(c)) for l,c in basis]
        size=max(len(c) for _,c in polys)
        moments={}
        for l,_ in polys:
            if l not in moments:
                moments[l]=[sum(a*(1-l**(i+j+1))/(i+j+1) for j,a in enumerate(weight))
                            for i in range(2*size-1)]
        def row(i):
            li,ci=polys[i]
            out=[]
            if li==0 and p!='cubic':
                mm=moments[li]
                # First multiply by the Hankel moment matrix.
                left=[sum(a*mm[u+v] for u,a in enumerate(ci)) for v in range(len(ci))]
                for _,cj in polys[:i+1]:
                    out.append(sum(a*b for a,b in zip(left,cj)))
            else:
                for lj,cj in polys[:i+1]:
                    mm=moments[max(li,lj)]
                    out.append(sum(a*b*mm[u+v] for u,a in enumerate(ci)
                                   for v,b in enumerate(cj)))
            return out
        lower=[row(i) for i in range(len(basis))]
        forms.append([[lower[max(i,j)][min(i,j)] for j in range(len(basis))]
                      for i in range(len(basis))])
    return forms


def dec(frac):
    return D(frac.numerator)/D(frac.denominator)


def combine(a,b,r):
    return [[x+r*y for x,y in zip(u,v)] for u,v in zip(a,b)]


def eigen(num,den,prec):
    # Left and right triangular whitening, then cyclic symmetric Jacobi.
    n=len(den)
    idx=range(n)
    L=[[D(0)]*n for _ in idx]
    for i in idx:
        for j in range(i+1):
            s=dec(den[i][j])-sum(L[i][k]*L[j][k] for k in range(j))
            L[i][j]=s.sqrt() if i==j else s/L[j][j]
    def forward(a):
        y=[]
        for i in idx:
            x=[(a[i][j]-sum(L[i][k]*y[k][j] for k in range(i)))/L[i][i] for j in idx]
            y.append(x)
        return y
    r=forward([[dec(x) for x in row] for row in num])
    a=forward(list(zip(*r)))
    tol=max(abs(a[i][i]) for i in idx)*D(10)**(9-prec)
    for _ in range(80):
        done=True
        for i in idx:
            for j in range(i+1,n):
                off=a[i][j]
                if abs(off)<tol:
                    continue
                done=False
                b=(a[j][j]-a[i][i])/(2*off)
                t=(1 if b>=0 else -1)/(abs(b)+(1+b*b).sqrt())
                c=1/(1+t*t).sqrt()
                s=t*c
                a[i][i]-=t*off
                a[j][j]+=t*off
                a[i][j]=a[j][i]=D(0)
                for k in idx:
                    if k==i or k==j:
                        continue
                    x,y=a[k][i],a[k][j]
                    a[k][i]=a[i][k]=c*x-s*y
                    a[k][j]=a[j][k]=s*x+c*y
        if done:
            return sorted([a[i][i] for i in idx],reverse=True)
    raise ArithmeticError("Jacobi convergence")


def compute(data,prec):
    t,h=F(str(data['taper'])),F(str(data['hub']))
    speeds=[F(str(s)) for s in data['speeds']]
    k=data['harmonic']
    res={}
    orders=[]
    for p in ('cubic',9,15,21):
        B,C,M=assembly(t,h,p)
        def freq(s):
            eig=eigen(M,combine(B,C,s*s),prec)
            assert min(eig)>0
            return [1/e.sqrt() for e in eig[:3]]
        if p=='cubic':
            res['cubic']=[freq(s) for s in speeds]
            res['probe']=[dec(q[0][0]) for q in (B,C,M)]
        elif p==15:
            res['ritz']=[freq(s) for s in speeds]
            eig=eigen(combine([[k*k*x for x in r] for r in M],C,-1),B,prec)
            res['crossings']=[1/e.sqrt() for e in eig if e>0 and e*dec(speeds[-1])**2>=1]
        else:
            orders.append(freq(speeds[-1]))
    res['orders']=orders
    return res


def answer(data,prec=45):
    def floats(x):
        return [floats(t) for t in x] if isinstance(x,list) else float(x)
    with localcontext() as ctx:
        ctx.prec=prec
        return {k:floats(v) for k,v in compute(data,prec).items()}


if __name__=='__main__':
    import json
    from pathlib import Path
    print(json.dumps(answer(json.loads(Path('input.json').read_text()))))
