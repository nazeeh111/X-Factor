"""Exact rational finite cover. Only the standard library is needed."""
from fractions import Fraction as F
from math import factorial
from itertools import product
def decay(x):
    t=F(1)
    s=t
    for j in range(1,25):
        t=t*x/j
        s+=t
    return 1/(s+t*x/25/(1-x/26)),1/s

def upper(e,d):
    h,H=decay(e/F(".775"))
    c,C=decay(e*4)
    g,G=decay(d/F(".775"))
    z,Z=decay(d*4)
    den=g*(1+c)-Z*(1+H)
    assert den>0
    return (H-c+G-z)/den

def slope(m,n,r,a):
    return m+(n-m)*r*(a-m)/(n-a+r*(a-m))

def amplitude(r):
    # least multiple of 1/10000 with 10th power at least r**13
    a,b=0,10000
    while b-a>1:
        mid=(a+b)//2
        if F(mid,10000)**10>=r**13:b=mid
        else:a=mid
    return F(b,10000)

def main():
    egrid=[]
    for i in range(5,15):
        lo,hi=F(i,100),F(i+1,100)
        x=F("1.16")*lo
        a=(1+x/(1+x)/(F("2.54")*F(".219")))/2
        b=max(upper(hi,d) for d in (F(".5"),F("1.015")))
        b=F(int(b*100000)+1,100000)
        egrid.append((a,b))
    rgrid=[(F(i-1,40),F(i,40),amplitude(F(i,40))) for i in range(1,41)]
    L=F("1.016")
    count=0
    q=128
    for i in range(29,43):
        n,N=F(i,20),F(i+1,20)
        m=(n-F("2.113"))/(2*n-1)
        M=min(0,(L*(N-1)-F("1.048"))/(N+L*(N-1)))
        for (a0,b0),(r,R,z) in product(egrid,rgrid):
            count+=1
            a=slope(m,N,r,a0)
            b=slope(M,n,R,b0)
            if b<=1 or (1+L)*a>=L:continue
            T=(1+a)/(1+L*(1-a))
            w=3*F(".219")*z*(1-(1-R)*(a0-M)/(N-M))
            Y=(1+w*a)/(1+w*L*(1-a))
            assert 0<Y<1
            while T*Y**(q-2)<=1-1/b:
                q-=1
                assert q>=2
    print(count,"cells. Uniform order through",q)
    if q<3:raise ValueError("insufficient bound")
if __name__=="__main__":
    main()
