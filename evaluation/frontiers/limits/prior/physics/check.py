"""Independent checks of the two remaining universal inequalities in the span-six argument.
Run with standard Python 3.8 or later. All numbers are exact fractions.
"""
from fractions import Fraction as F
from math import comb

m, lmax = F(1,1000), F(7,1000)
parts = [(5,0,100,0),(6,0,60,0),(6,60,73,250),(6,73,77,291),(6,77,100,302)]

def bernstein_positive(c, depth=0):
    # c are the Bernstein coefficients on the current interval.
    if min(c)>0:
        return True
    if c[0]<=0 or c[-1]<=0 or depth>=12:
        return False
    left,right = [],[]
    while c:
        left.append(c[0])
        right.append(c[-1])
        c=[(a+b)/2 for a,b in zip(c,c[1:])]
    return bernstein_positive(left, depth+1) and bernstein_positive(right[::-1],depth+1)

def thermal(W,cap,a,b,depth=0):
    # Lower polynomial for (8) divided by 1-p. Eleven binomial terms, four log terms.
    if depth>36: raise ArithmeticError('unresolved thermal interval')
    def f(p):
        t=(1-p)/(1+p)
        return 2*sum(t**i/(i+1) for i in (0,2,4,6))/(W*(1+p))
    y=(1-a)*f(a)
    if not 0<=y<1: raise ArithmeticError('invalid exponent bound')
    k=min(F(3,100),cap/(1-a))
    u=F(9903,2500)
    coeff=[(4-u)*(1+(1-lmax)*k)]
    v=(u-(1-a)*(1+k))*f(b)
    for i in range(1,12):
        coeff.append(v/i)
        v*=1-y/i
    coeff[1]+=(u-1)*k-1
    bc=[sum(coeff[i]*F(comb(j,i),comb(11,i)) for i in range(j+1)) for j in range(12)]
    if bernstein_positive(bc): return 1
    c=(a+b)/2
    return thermal(W,cap,a,c,depth+1)+thermal(W,cap,c,b,depth+1)

def rates(cap, p, x, a, depth=0):
    # p, x, a enclose p, xi and alpha. Strict positive U, E allow clipping.
    if depth>64: raise ArithmeticError(('unresolved rate box',p,x,a))
    s,t=p
    i,j=x
    r,q=a
    j=min(j,1/(1+s))
    beta=min(cap,F(3,100)*(1-s))
    q=min(q,15*beta*j)
    if i>j or q<r: return 0
    z,Z=1-q,1-r
    chi=min(q/(2+2*s)+beta*j,F(33,2000)*j)
    eta=max(i,1-t*j-lmax*chi)
    C=(r+m)/(Z*(1+lmax/2))
    B=(eta-chi)*C-chi*(1+(1-s*i)/z)
    if B>=0: return 1
    d,D=1-t*Z,1-s*z
    K=Z*(t+lmax/2)
    e,E=eta-j,1-s*i-i
    e=max(0,e)
    M0,M1=(1-t*j)*(1+i/Z),(1-s*i)*(1+j/z)
    T=s*max(0,i-chi)
    U=max(0,T*d-chi*t*(1+j/z)*K)
    G=t if i*U>chi*(M1*K+E*D) else 2*t/(1+t)+lmax/2
    # (16) left minus right = H*B + (E0*Gamma*C + m*eta*(1+xi/z))*U + T*m^2*M
    # B<0 in the bound, so bound H from above. Gamma >= p in both branches.
    if (E*G*D+m*M1*K)*B + (e*s*C+m*eta*(1+i/Z))*U+T*m*m*M0>0:
        return 1
    args=[(s,t),(i,j),(r,q)]
    h=max(range(3),key=lambda k:(args[k][1]-args[k][0])*(1,1,80)[k])
    u,v=args[h]
    args[h]=(u,(u+v)/2)
    count=rates(cap,*args,depth+1)
    args[h]=((u+v)/2,v)
    return count+rates(cap,*args,depth+1)

if __name__=='__main__':
    for W,a,b,c in parts:
        l,r,cap=F(a,100),F(b,100),F(c,100000)
        print(W,l,r,cap,'thermal',thermal(W,cap,l,r),flush=True)
        if c: print('rate boxes',rates(cap,(l,r),(F(0),F(5,8)),(F(0),F(29,1000))),flush=True)
