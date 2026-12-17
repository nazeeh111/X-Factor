from math import comb
from fractions import Fraction as F

class P(dict):
    def __add__(self,b):
        t=P(self)
        for ij,c in poly(b).items():
            t[ij]=t.get(ij,0)+c
        return t
    __radd__=__add__
    def __neg__(self):
        return P({ij:-v for ij,v in self.items()})
    def __sub__(self,b):return self+(-b)
    def __rsub__(self,b):return -self+b
    def __mul__(self,b):
        p=P()
        for (i,j),x in self.items():
            for (k,l),y in poly(b).items():
                if x and y:
                    ij=i+k,j+l
                    p[ij]=p.get(ij,0)+x*y
        return p
    __rmul__=__mul__

def poly(v):
    return v if isinstance(v,P) else P({(0,0):v})

a=P({(1,0):1})
b=P({(0,1):1})
S=poly(1)
for i in range(9):S=1+a*S
L=S*(1+a)

def expressions(w, m):
    # m is 1000 times the upper or lower bound for b*(-log b)
    Z=1+a+b
    C=1000*(9*(S-1)*(1+a)+(3*(b-w)-2*(1-w)*Z)*L)
    D=18000*a-4000*(1-w)*a*(1-a)*S+(1+2*w)*m*L
    M=2000*a*(1-a)+m*(1+a)
    H=D*Z- (9*(S-1)+(3*(b-w)-2*(1-w)*Z)*S)*M
    return H,125*H*(C+D)-46*C*C

def check(p,lo=F(1,2),hi=F(1),m=F(0),n=F(1),elev=0):
    x=max(i for i,j in p if p[i,j])+elev
    y=max(j for i,j in p if p[i,j])+elev
    def basis(t,r,l,h):
        # (1+u)^t ((l+h*u)/(1+u))^r
        k=[1]
        for j in range(t):
            aa,bb=(l,h) if j<r else (1,1)
            k=[aa*i+bb*j for i,j in zip(k+[0],[0]+k)]
        return k
    B=[basis(x,i,lo,hi) for i in range(x+1)]
    D=[basis(y,j,m,n) for j in range(y+1)]
    out=[[0]*(y+1) for _ in range(x+1)]
    for (i,j),v in p.items():
        if not v: continue
        for ix,s in enumerate(B[i]):
            if not s:continue
            for iy,d in enumerate(D[j]):
                if d:out[ix][iy]+=v*s*d
    bad=[(ix,iy,out[ix][iy]) for ix in range(x+1) for iy in range(y+1) if out[ix][iy]<=0]
    print(x,y,len(bad),bad[:4])
    return not bad

for w in (0,b):
    for m in (0,279+280*b):
        for p in expressions(w,m):
            assert check(p)
