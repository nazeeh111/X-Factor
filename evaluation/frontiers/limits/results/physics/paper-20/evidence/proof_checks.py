"""Optional exact checks supporting the analytic proof in report.md.
The polynomial checks are identities over Q, not sampled equality tests."""
from fractions import Fraction as F

if not __debug__:
    raise RuntimeError("Enable assertions")

def expminus(x):
    """Bound exp(-x) by reciprocal positive Taylor series with tail."""
    x=F(x)
    assert 0<=x<=3
    term=acc=F(1)
    for n in range(1,33):
        term*=x/n
        acc+=term
    upper=acc+(term*x/33)/(1-x/34)
    return 1/upper,1/acc

def constants():
    lo,hi=F(".109"),F(1,9)
    assert expminus(1+lo)[0]>3*lo
    assert expminus(1+hi)[1]<3*hi
    t0,t1=F(".09899157811385210658"),F(".09899157811385210659")
    assert lo<t0/(1-t0)<t1/(1-t1)<hi
    assert expminus(1/(1-t0))[0]>3*t0/(1-t0)
    assert expminus(1/(1-t1))[1]<3*t1/(1-t1)
    print("0.09899157811385210658 < t_* < 0.09899157811385210659")
    assert expminus(F(4,3))[1]<F(1,3)
    assert expminus(F(7,6))[1]<F(5,16)
    assert expminus("1.28")[1]<F(".28")
    assert F(".26")/(1-expminus(F(".26")/lo)[0])>F(".28")
    assert expminus(".26")[0]>F(3,4)
    assert 2*lo-3*lo**2/4>F(".209")
    assert F(".321")*expminus(".43")[1]<F(".209")
    assert expminus("1.19")[1]<F(1,3)
    assert F(".26")*(1+lo)/lo<3
    assert (1+5*lo)/(16*(1+hi)**2)>F(".07")
    assert expminus(2)[0]>F(".13")
    assert F(".085")**2<4*F(".07")*F(".0592")
    assert F(4,6)>(F(4,3)-F(1,2)-F(1,24))**2
    print("Rational bounds for proof constants verified.")

class Poly:
    """Sparse polynomials in formal variables, using sorted monomial tuples."""
    def __init__(self,terms):
        self.d={k:F(v) for k,v in terms.items() if v}
    def __add__(self,r):
        d=self.d.copy()
        for k,v in poly(r).d.items():
            d[k]=d.get(k,0)+v
        return Poly(d)
    __radd__=__add__
    def __neg__(self):return Poly({k:-v for k,v in self.d.items()})
    def __sub__(self,r):return self+(-poly(r))
    def __rsub__(self,r):return (-self)+r
    def __mul__(self,r):
        d={}
        for k1,a in self.d.items():
            for k2,b in poly(r).d.items():
                k=tuple(sorted(k1+k2))
                d[k]=d.get(k,0)+a*b
        return Poly(d)
    __rmul__=__mul__
    def __truediv__(self,r):return self*(F(1)/r)
    def __eq__(self,r):return self.d==poly(r).d

def poly(a):
    return a if isinstance(a,Poly) else Poly({():a})

def syms(names):
    return [Poly({(x,):1}) for x in names.split()]

def dot(a,b):
    assert len(a)==len(b)
    return sum(x*y for x,y in zip(a,b))

def identities():
    u,v,w=syms('u v w')
    S,T,Q=1+u,1+u+v,1+u+v+w
    a,b,l,d,e,k=syms('a b l d e k')
    q=[1,u,v,w]
    rates=[[0,a,b,l],[a,0,d,e],[b,d,0,k],[l,e,k,0]]
    delta,eps,gamma=d-b,e-l,k-e
    B,C=(b+d)/2,(l+e)/2
    def L(f):
        return [sum(q[j]*rates[i][j]*(f[i]-f[j]) for j in range(4))
                for i in range(4)]
    H3=(1-u)*(a-b)+(u+v/2)*delta
    H4=(1-u)*(a-l)+(u+w/2)*eps
    assert H3==a*(1-u)-b*(1+v/2)+d*(u+v/2)
    assert H4==a*(1-u)-l*(1+w/2)+e*(u+w/2)
    tau,g,j,p=syms('tau g j p')
    F1=[2*u+v,-2-v,-(1-u),0]
    F2=[v,v,-S,0]
    F3=[w,w,w,-T]
    f=[dot([tau,g,p],row) for row in zip(F1,F2,F3)]
    assert dot(q,f)==0
    def coords(f):return [(f[0]-f[1])/2,(f[0]+f[1])/2-f[2],(f[0]+f[1])/2-f[3]]
    assert coords(f)[:2]==[T*tau,T*g] and f[3]==-T*p
    A=[[S*a+v*B+w*C,-v*delta/2,-w*eps/2],
       [-H3-w*eps/2,v*B+b+u*d+w*k,w*(C-k)],
       [-H4-v*delta/2,v*(B-k),w*C+l+u*e+v*k]]
    assert coords(L([tau,-tau,-g,-j]))==[dot(row,[tau,g,j]) for row in A]
    assert T*(H4+v*delta/2)-v*(H3+w*eps/2)==S*H4+v*((1-u)*(B-l)+u*eps)
    assert l+u*e+v*k-T*C==v*(k-C)-(1-u)*eps/2
    r,s=syms('r s')
    f=[1,-r,-s,-p]
    centered=dot(q,f)
    assert Q*l-L(f)[0]-l*centered==u*(l-a)*(1+r)+v*(l-b)*(1+s)
    assert L(f)[3]+Q*l*p==eps*(1-(u+v+w)*p)+v*gamma*(s-p)-e*centered
    D=2*u+2*v-u*v+w*(3+u-v)/2
    assert D==(1+w/2)*(2*u+v)+(v+w/2)*(1-u)+w*(1-v)
    assert D==((u+v+w)*(1-u)+(u+w/2)*T)+v*(1-u)+w*(u-v)
    assert 3*(2*u+v)/2-D==(u-v)*(F(1,2)-u/6)+u*v+(u/3-w)*(3+u-v)/2
    A,B,C,P,R,W=syms('A B C P R W')
    Z3=1+P+R
    def numerator(f):return -dot(f,[1,P,R,W])
    def scaled_decay(f):return -dot(f,[0,A*P,B*R,C*W])
    N1,N2,N3=map(numerator,[F1,F2,F3])
    assert N1==(2+v)*(P-u)+(1-u)*(R-v)==(2+R)*(P-u)+(1-P)*(R-v)
    assert N2==S*(R-v)-v*(P-u)==(1+P)*(R-v)-R*(P-u)
    assert N3==T*(W-w)-w*(P-u)-w*(R-v)
    assert Z3*scaled_decay(F1)-(A*P+B*R)*N1==T*((2+R)*A*P+(1-P)*B*R)
    assert Z3*scaled_decay(F2)-(A*P+B*R)*N2==T*((1+P)*B*R-R*A*P)
    assert (Z3+W)*scaled_decay(F3)-(A*P+B*R+C*W)*N3==Q*W*(C*Z3-A*P-B*R)
    print("Checked the quotient, eigenvector decomposition, residual identities,")
    print("fourth-state estimate, temperature numerators and derivative identities.")

if __name__=="__main__":
    constants()
    identities()
