"""Resolve the observed host differences with rational bounds on all three tails."""
from fractions import Fraction as F
from hashlib import sha256
from math import isqrt, prod, ulp
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
SCALE=10**40


def need(ok,why):
    if not ok:
        raise ValueError(why)


def scatter(data):
    """Rational elimination, carrying x and 1 through the same positive pivots."""
    x,u=zip(*data["obs"])
    n=len(x)
    need(n==16,"Other degrees of freedom")
    a=[[F(u[i]**2 if j==i else 0) for j in range(n)]+[F(x[i]),F(1)] for i in range(n)]
    for i,j,rho in data["links"]:
        a[i-1][j-1]=a[j-1][i-1]=rho*u[i-1]*u[j-1]
    xx=x1=one=F(0)
    for k,row in enumerate(a):
        d=row[k]
        need(d>0,"Indefinite covariance")
        xx+=row[n]**2/d
        x1+=row[n]*row[n+1]/d
        one+=row[n+1]**2/d
        for other in a[k+1:]:
            scale=other[k]/d
            if scale:
                for j in range(k,n+2):
                    other[j]-=scale*row[j]
    m=x1/one
    top=max(abs(v-m)/w for v,w in zip(x,u))
    k=max(10,-((-5*top)//1))
    need(k==10 or F(k-1,5)<top<=F(k,5),"Expansion grid")
    return (xx-x1*m)*F(100,k*k),k


def angle(p):
    # Consecutive alternating sums bracket atan(1/p).
    value=F(0)
    for j in range(36):
        value+=F((-1)**j,(2*j+1)*p**(2*j+1))
    return value,value+F(1,73*p**73)


def square_root(q):
    n=isqrt((q.numerator*SCALE**2)//q.denominator)
    return F(n,SCALE),F(n+1,SCALE)


def series(x,a):
    """Bound sum x^n / ((a+1)...(a+n)) using a geometric tail."""
    total=term=F(1)
    for n in range(1,201):
        term*=x/(a+n)
        total+=term
    fraction=x/(a+201)
    need(0<fraction<1,"Tail bound")
    return total,total+term*fraction/(1-fraction)


def bounds(q):
    # P(15/2,x)=x^7 sqrt(x/pi) series(x,15/2)/(exp(x) product(1/2,...,15/2)).
    # P is the lower regularized gamma function. pi uses Machin's formula.
    l1,u1=angle(5)
    l2,u2=angle(239)
    lo,hi=16*l1-4*u2,16*u1-4*l2
    a=F(15,2)
    c=prod(F(i,2) for i in range(1,16,2))
    t=(q*SCALE)//2
    def p(x,direction):
        num=series(x,a)[direction]
        den=series(x,0)[1-direction]
        r=square_root(x/(lo if direction else hi))[direction]
        return x**7*r*num/(den*c)
    low=1-p(F(t+1,SCALE),1)
    high=1-p(F(t,SCALE),0)
    need(0<low<=high<1 and high-low<F(1,10**33),"Uncertain probability")
    return low,high


def main():
    raw=(HERE/"ubuntu-24.04.json").read_bytes()
    need(sha256(raw).hexdigest()=="da1ec32ce5219b7623f83ea0d1b6f7d34ee3215f32f909fa74d6dbdd34cc7ef4",
         "Changed numerical differences")
    observed={}
    for line in (HERE/"reproduction.jsonl").read_bytes().splitlines():
        row=json.loads(line)
        observed[row["uid"],row["variant"]]=json.loads(bytes.fromhex(row["output"]))
    delta=json.loads(raw)
    need(len(delta)==len({(uid,v) for uid,v,_ in delta})==45,"Coverage")
    for name in ("base","correction","stress"):
        x=json.loads((HERE/"cases/B"/(name+".json")).read_bytes(),parse_float=F)
        q,k=scatter(x)
        low,high=bounds(q)
        errors=[]
        for uid,v,fields in delta:
            if v!=name:
                continue
            need(len(fields)==1 and fields[0][0]==["expanded",3],"Other value changed")
            record=observed[uid,v]
            a,b=record["expanded"][3],fields[0][1]
            need(k==record["tenths"] and 0<abs(a-b)<=3*ulp(a),"Scale or platform difference")
            for value in (a,b):
                error=max(abs(F(value)-target) for target in (low,high))
                need(error<F(1,10**8) and (value<.05)==(high<F(1,20)) and
                     not low<=F(1,20)<=high,"Tail decision changed")
                errors.append(error)
        need(len(errors)==30,"Missing values")
        print(name,"probability times 10^35 between",int(low*10**35),"and",int(high*10**35)+1,
              "absolute error below",(int(max(errors)*10**24)+1),"times 10^-24")


if __name__=="__main__":
    main()
