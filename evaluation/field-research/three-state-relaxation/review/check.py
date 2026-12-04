#!/usr/bin/env python3
"""Independent stdlib-only checks. Run: python3 check.py. No project imports."""
from fractions import Fraction as F
from math import exp, log, sqrt, fsum
import json

def mv(A,v): return [sum(a*b for a,b in zip(row,v)) for row in A]
def dot(x,y): return sum(a*b for a,b in zip(x,y))
def sub(x,y): return [a-b for a,b in zip(x,y)]
def scaled(v,a): return [a*x for x in v]
def add(x,y): return [a+b for a,b in zip(x,y)]
def gibbs_z(z):
    w=[1,z,z*z]; return [a/sum(w) for a in w]
def gibbs(E,T):
    w=[exp(-a/T) for a in E]; return [a/sum(w) for a in w]
def eigs(A):
    tr=sum(A[i][i] for i in range(3))
    c=sum(A[i][i]*A[j][j]-A[i][j]*A[j][i] for i in range(3) for j in range(i+1,3))
    return (tr+sqrt(tr*tr-4*c))/2,(tr-sqrt(tr*tr-4*c))/2

def modes(A,p,pb,ls,lf):
    d=sub(p,pb); qd=mv(A,d)
    s=[(a-lf*b)/(ls-lf) for a,b in zip(qd,d)]
    return s,sub(d,s)
def pearson(x,pb): return sum(a*a/b for a,b in zip(x,pb))
def at(s,f,t,ls,lf): return add(scaled(s,exp(ls*t)),scaled(f,exp(lf*t)))
def kl(d,pb):
    # cancellation-free KL using sum delta=0; robust for small delta/pi
    out=[]
    for x,b in zip(d,pb):
        u=x/b
        if abs(u)<1e-3:
            val=sum((-1)**n*u**n/(n*(n-1)) for n in range(2,16))
        else: val=(1+u)*log(1+u)-u
        out.append(b*val)
    return fsum(out)
def root(fun,a,b):
    fa=fun(a)
    assert fa*fun(b)<0
    for _ in range(100):
        m=(a+b)/2
        if fa*fun(m)>0: a=m
        else: b=m
    return (a+b)/2

def rational():
    Q=[[F(-47,42),F(71,21),F(92,21)], [F(71,84),F(-143,42),F(2,21)], [F(23,84),F(1,42),F(-94,21)]]
    pb=gibbs_z(F(1,4)); pc=gibbs_z(F(1,3))
    assert all(sum(Q[i][j] for i in range(3))==0 for j in range(3))
    assert mv(Q,pb)==[0]*3
    assert all(Q[i][j]>0 for i in range(3) for j in range(3) if i!=j)
    assert all(Q[i][j]*pb[j]==Q[j][i]*pb[i] for i in range(3) for j in range(3))
    ls,lf=F(-4),F(-5)
    # Direct exact polynomial check Q(Q+4I)(Q+5I)=0.
    for basis in ([1,0,0],[0,1,0],[0,0,1]):
        x=add(mv(Q,basis),scaled(basis,5)); x=add(mv(Q,x),scaled(x,4)); assert mv(Q,x)==[0]*3
    sc,fc=modes(Q,pc,pb,ls,lf); Ac,Bc=pearson(sc,pb),pearson(fc,pb)
    assert dot(sc,[x/b for x,b in zip(fc,pb)])==0
    cases=[]
    for zh in [F(1,2),F(49,100),F(3,5)]:
        ph=gibbs_z(zh); sh,fh=modes(Q,ph,pb,ls,lf)
        Ah,Bh=pearson(sh,pb),pearson(fh,pb)
        da,db=Ah-Ac,Bh-Bc
        tcross=log(float(db/-da))/2 if da<0 and db>-da else None
        assert pearson(sub(ph,pb),pb)>pearson(sub(pc,pb),pb)
        if tcross is not None:
            fun=lambda t: float(da)+float(db)*exp(-2*t)
            assert fun(0)>0 and fun(tcross+1)<0
        cases.append(dict(hot_z=str(zh),slow_vector=list(map(str,sh)),fast_vector=list(map(str,fh)),A=str(Ah),B=str(Bh),delta_A=str(da),delta_B=str(db),crossing=tcross,strong=(sh==[0,0,0]),asymptotic_ratio=float(Ah/Ac)))
    return dict(eigenvalues=[str(ls),str(lf)],bath=list(map(str,pb)),cold_slow=list(map(str,sc)),cold_fast=list(map(str,fc)),cold_A=str(Ac),cold_B=str(Bc),cases=cases)

def luraz():
    # Lu-Raz, PNAS 114 (2017), Eq.3 and three-state text / Fig.2.
    E=[0.,.1,.7]; Tb=.1; Tc=.42; Th=1.3; Gamma=1.
    B=[[0.,1.5,.8],[1.5,0.,1.2],[.8,1.2,0.]]
    R=[[0. if i==j else Gamma*exp(-(B[i][j]-E[j])/Tb) for j in range(3)] for i in range(3)]
    for j in range(3): R[j][j]=-sum(R[i][j] for i in range(3) if i!=j)
    pb=gibbs(E,Tb); pc=gibbs(E,Tc); ph=gibbs(E,Th)
    ls,lf=eigs(R)
    sc,fc=modes(R,pc,pb,ls,lf); sh,fh=modes(R,ph,pb,ls,lf)
    fun=lambda t: kl(at(sh,fh,t,ls,lf),pb)-kl(at(sc,fc,t,ls,lf),pb)
    cross=root(fun,0,100)
    # Independent elementary Euler-product converges to the matrix exponential;
    # check modal propagator at t=10 without spectral coefficients in the iteration.
    def euler(p,t,n):
        dt=t/n
        for _ in range(n): p=add(p,scaled(mv(R,p),dt))
        return p
    checks=[]
    for n in [1000,10000,100000]:
        err=max(abs(a-b) for a,b in zip(euler(ph[:],10,n),add(pb,at(sh,fh,10,ls,lf))))
        checks.append(dict(steps=n,max_error=err))
    slow_ratio=pearson(sh,pb)/pearson(sc,pb)
    def slow_derivative(T):
        p=gibbs(E,T); mean=dot(p,E)
        dp=[a*(e-mean)/T**2 for a,e in zip(p,E)]
        return [(a-lf*b)/(ls-lf) for a,b in zip(mv(R,dp),dp)][1]
    turning=root(slow_derivative,.2,.8)
    # A second route eliminates p3 and uses a left eigenvector of the 2x2 ODE.
    M=[[R[i][j]-R[i][2] for j in (0,1)] for i in (0,1)]
    left=[1.,(ls-M[0][0])/M[1][0]]
    def amp(T): return dot(left,sub(gibbs(E,T)[:2],pb[:2]))
    turning_fd=root(lambda T:(amp(T+1e-6)-amp(T-1e-6))/2e-6,.39,.42)
    assert abs(turning-turning_fd)<1e-8
    Ac,Bc,Ah,Bh=[pearson(v,pb) for v in (sc,fc,sh,fh)]
    pearson_cross=log((Bh-Bc)/(Ac-Ah))/(2*(ls-lf))
    return dict(source='https://pmc.ncbi.nlm.nih.gov/articles/PMC5441807/',Gamma=Gamma,E=E,B=B,Tb=Tb,Tc=Tc,Th=Th,R=R,eigenvalues=[ls,lf],bath=pb,cold=pc,hot=ph,cold_slow=sc,hot_slow=sh,slow_amplitude_ratio=sqrt(slow_ratio),strong_hot=all(abs(x)<1e-12 for x in sh),KL_crossing=cross,Pearson_crossing=pearson_cross,turning_T=turning,independent_2x2_finite_difference_turning_T=turning_fd,ordering=[dict(t=t,cold_KL=kl(at(sc,fc,t,ls,lf),pb),hot_KL=kl(at(sh,fh,t,ls,lf),pb),difference=fun(t)) for t in [0,8,9,10,20,100]],independent_euler_convergence=checks)

if __name__=='__main__': print(json.dumps(dict(rational=rational(),Lu_Raz=luraz()),indent=2))
