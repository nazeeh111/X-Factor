"""Recheck each strict reversal independently of the submitted two-mode solver.

Use the column transition matrix I+R/4, Poisson weights through 80, and
a geometric tail on each probability coordinate. Only positive arguments
enter sqrt and log. Every nearest decimal operation is widened by one
representable point on either side. All inputs below are exact decimals.
"""
from decimal import Context, Decimal as D, ROUND_HALF_EVEN, getcontext
from time import perf_counter,process_time
ctx=getcontext()
ctx.prec=67
ctx.rounding=ROUND_HALF_EVEN
def box(x):return x if isinstance(x,I) else I(x)
class I:
    def __init__(self,l,h=None):
        self.l=D(l)
        self.h=D(l if h is None else h)
        assert self.h>=self.l
    def _pad(lo,hi):
        return I(lo.next_minus(),hi.next_plus())
    def __neg__(self):return I(self.h.copy_negate(),self.l.copy_negate())
    def __add__(self,y):
        y=box(y)
        return I._pad(self.l+y.l,self.h+y.h)
    __radd__=__add__
    def __sub__(self,y):return self+-box(y)
    def __rsub__(self,x):return box(x)+-self
    def __mul__(self,y):
        y=box(y)
        pp=[a*b for a in (self.l,self.h) for b in (y.l,y.h)]
        return I._pad(min(pp),max(pp))
    __rmul__=__mul__
    def __truediv__(self,y):
        y=box(y)
        assert y.l>0
        return self*I._pad(1/y.h,1/y.l)
    def log(self):
        assert self.l>0
        return I._pad(self.l.ln(),self.h.ln())
    def exp(self):return I._pad(self.l.exp(),self.h.exp())
    def root(self):
        assert self.l>0
        return I._pad(self.l.sqrt(),self.h.sqrt())
    def __repr__(self):return f'[{self.l},{self.h}]'
def run(B23,decay):
    q=range(3)
    e=list(map(I,['0','.15','1.015']))
    b={(0,1):I('2.5'),(0,2):I('1.015'),(1,2):I(B23)}
    assert D('9.5')<=D(B23)<=D('10.5') and 0<D(decay)<1
    bath=I('9.5')
    R=[[I(0) if i==j else ((e[j]-b[tuple(sorted((i,j)))])/bath).exp() for j in q] for i in q]
    for j in q:R[j][j]=-sum(R[i][j] for i in q)
    trace=sum(R[i][i] for i in q)
    tr2=sum(R[i][j]*R[j][i] for i in q for j in q)
    gap=(2*tr2-trace*trace).root()
    t=-I(decay).log()/gap
    x=4*t
    assert x.l>0 and x.h<5
    P=[[R[i][j]/4+(1 if i==j else 0) for j in q] for i in q]
    assert min(z.l for row in P for z in row)>0
    def gibbs(T):
        w=[(-a/T).exp() for a in e]
        return [v/sum(w) for v in w]
    pi=gibbs(bath)
    def solve(T):
        v=gibbs(I(T))
        m=I(1)
        h=v.copy()
        for k in range(1,81):
            v=[sum(P[i][j]*v[j] for j in q) for i in q]
            m=m*x/k
            h=[h[i]+m*v[i] for i in q]
        tail=m*x/81/(1-x/82)
        return [((z+I(0,tail.h))*(-x).exp()/p).log() for z,p in zip(h,pi)]
    c=solve('.25')
    h=solve('.775')
    def sign(n):
        n=I(n)
        return sum(pi[i]*((n*c[i]).exp()-(n*h[i]).exp()) for i in q)/(n*(n-1))
    return t,sign
data=[
 ('01/09/05/15','10.2','.3107','208','209'),
 ('01-extra','10.21154','.3108259','208.564336','208.564337'),
 ('02','10.21','.31083','208','209'),
 ('03/12','10.212','.31083','208','209'),
 ('04/11','10.213','.31084','208','208.57'),
 ('06/13','10.5','.31354','209','210'),
 ('06/08/14','10.21','.3109','208','209'),
 ('07/16','10.2','.311','208','209'),
 ('10','10.21','.31083','208','208.565'),
 ('13','10.21','.3109','208.56','208.57')]
if __name__=='__main__':
    a=perf_counter()
    b=process_time()
    for name,B,r,lo,hi in data:
        t,sign=run(B,r)
        d1,d2=sign(lo),sign(hi)
        assert d1.l>0>d2.h
        print(name,B,r,'time',t,'positive',lo,d1,'negative',hi,d2,flush=True)
    print('Tests passed. Elapsed seconds',perf_counter()-a,'CPU seconds',process_time()-b)
