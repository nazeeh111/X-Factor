"""Exact arithmetic checks of the large-depth margins and sample identities."""
from fractions import Fraction as R
from math import ceil, floor


def margins():
    # Lower bounds in Sections 2 and 3.
    assert R(31+6,31) < R(6,5)
    assert R(50,7) == R(10*50,50+2*10)
    assert 1-3/R("23.7") > R("0.87")
    assert 1+120/(R("0.87")*50) < 4
    assert 1+120/(R("0.87")*227) < 2
    assert R(3,2)*109/112 > R("1.45")

    t=R(229)
    def cost(b):
        b=R(b)
        return b**2/(4*t)+(b**2+b**3)/(8*t**2)+(1+b/t)/(12*t)
    def density(b):
        return 1+(R(3,2)*t+b/8+1)*2*b/t**2
    assert density(R(10)) < R("1.14")
    # B>=2. Bound C/B term by term with B<=10 and 1/B<=1/2.
    assert 10/(4*t)+110/(8*t*t)+(R(1,2)+1/t)/(12*t)+14/t < R(1,12)
    assert cost(2)+31/t < R(1,6)
    assert cost(R(3,2))+R(31,2)*R(3,2)/t < R(1,9)
    assert cost(R(4,3))+(14+R(21,4))*R(4,3)/t < R("0.12") < R(5,24)
    assert cost(R(9,8))+14*R(9,8)/t+3*R(9,8)/16 < R("0.29") < R(20,54)
    # Small theta.
    b=R("1.018")
    assert 1+4/t < b and density(b)<R("1.02")
    assert 4*(4/t+3/t**2)<R("0.071") and 12*b/t<R("0.054")
    for n,x in ((0,R("0.1")),(0,1),(1,0),(1,1)):
        assert (-R("1.02")*n-b*(max(0,2*x-1)+R("0.071"))
                +R("1.45")*(n+x)-R("0.054"))>0


def identities():
    # These probes target equality in the floor comparisons. They supplement
    # the inequalities in the proof and do not extrapolate a sampled range.
    checked=0
    for q in (230,231,500):
        for offset in ("0","0.001","0.099","0.1","0.49","0.5","0.999","1","1.25","1.99"):
            A=R(offset)
            T=q+1-A
            n=floor(A)
            x=A-n
            N=q+1-n
            slopes=[R(1,3),R(1,2),R(2,3),R(1),R(9,4),R(89,10),4/T,3/T,1/T]
            for h in range(1,5):
                for delta in (-R(1,10000),0,R(1,10000)):
                    s=h-x+delta
                    if s>0:
                        slopes.append(s/(T-s))
            for theta in slopes:
                B=1+theta
                H=T*T/(2*B)
                P=[ceil(T-B*j) for j in range(ceil(T/B))]
                D=sum(P)
                F=sum(p*(3*p-3-2*q)//2 for p in P)
                assert F>=0 or F+R("1.45")*A*H>6*T
                z=T/B-floor(T/B)
                X=[T-B*j for j in range(len(P))]
                assert sum(X)==H+T/2+B*z*(1-z)/2
                assert sum(a*a for a in X)==T**3/(3*B)+T*T/2+B*T/6-B*B*z*(z-R(1,2))*(z-1)/3
                if theta>=4/T:
                    assert F+A*D>=6*T
                else:
                    K=floor(x+T*theta/B)
                    skipped=[ceil((i-x)*B/theta+x)-1 for i in range(1,K+1)]
                    assert sorted(set(range(1,N+1))-set(P),reverse=True)==[N-k for k in skipped]
                    assert 2*(F+n*D)==-sum((N-k)*(N-1-3*k) for k in skipped)
                    if A<R("0.1"):
                        assert F>=0
                checked+=1
    print("Exact margins passed. Rational row diagrams checked",checked)


if __name__=="__main__":
    margins()
    identities()
