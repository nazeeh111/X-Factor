"""Two compact-domain inequalities used in the hot-preparation proof."""
from certify import I, S as unit, F
from functools import lru_cache
def phi(t):
    # (1-exp(-t))/t = integral_0^1 exp(-ut) du; decreasing for t>=0.
    assert 0<=t.l<=t.u<=4*unit
    a=b=I(1)
    for j in range(1,68+1):
        a=a*(-t)/(j+1)
        prev=b
        b=b+a
    return I(prev.l,b.u)
@lru_cache(None)
def point(t):
    # t a nonnegative rational. Taylor series at 0 bounded by degrees 67 and 68.
    p=phi(I(t))
    return 1-I(t)*p,p
def monotone(lo,hi):
    a,b=point(lo)
    c,d=point(hi)
    return I(c.l,a.u),I(d.l,b.u)
def weight(lo,hi):
    r,p=monotone(lo,hi)
    R,_=monotone(49*lo/500,hi/10)
    _,a=monotone(9*lo/10,451*hi/500)
    return r,R,p,I(I('0.9').l,I('0.902').u)*R*a
@lru_cache(None)
def ydata(j,n):
    return weight(F(4*j,n),F(4*j+4,n))
@lru_cache(None)
def xdata(i,n):
    return weight(F(i,n),F(i+1,n))
def region(i,j,n):
    # Cover a=x/y in [i/n,(i+1)/n], y in [4j/n,4(j+1)/n].
    # Enlarge x to nearest multiple of 1/n on each side.
    a=I(I(F(i,n)).l,I(F(i+1,n)).u)
    s,T,p,ds=ydata(j,n)
    lx=4*i*j//n
    ux=(4*(i+1)*(j+1)-1)//n
    (r,R,_,dr),(r2,R2,_,dr2)=xdata(lx,n),xdata(ux,n)
    r=I(r2.l,r.u)
    R=I(R2.l,R.u)
    dr=a*I(dr2.l,dr.u)
    P=1+r
    H=s*p/(I('1.5')*P*s+r*(1-s))
    D=P+s+H*I(I(F(4*j,n)).l,I(F(4*j+4,n)).u)
    K=I('3.76')
    f=D*(a*R+T)-K*(dr+ds-H)
    g=T*D*(1+R*(1-a))-K*(P*ds-dr*s-(1+R)*H)
    return f,g
def check(i,j,n):
    a,b=region(i,j,n)
    if a.l>0 and b.l>0:
        return 1,n,a.l,b.l
    assert n<2048, (i,j,n,str(a),str(b))
    parts=[check(2*i+h,2*j+k,2*n) for h in (0,1) for k in (0,1)]
    return sum(t[0] for t in parts),max(t[1] for t in parts),min(t[2] for t in parts),min(t[3] for t in parts)
if __name__=='__main__':
    boxes,den,m1,m2=check(0,0,1)
    print('Leaves',boxes,'largest n',den,'bounds for normalized differences',I(m1,m1),I(m2,m2))
    # Bisection of the strictly decreasing threshold function.
    def sign(h):
        expo=point(1/(1-h))[0]
        diff=I((1-h)/h)*expo-3
        assert diff.l*diff.u>0
        return 1 if diff.l>0 else -1
    left,right=F(49,500),F(1,10)
    assert sign(left)==1 and sign(right)==-1
    for _ in range(90):
        mid=(left+right)/2
        if sign(mid)>0: left=mid
        else: right=mid
    print('threshold',I(I(left).l,I(right).u))
