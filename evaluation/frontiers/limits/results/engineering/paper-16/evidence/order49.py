"""Second spectral certificate. Only exact integer operations."""
from math import comb, factorial

# Index order is (distance factor, nonbacktracking degree).
indices = [(0,0),(1,0),(2,0),(0,1),(1,1),(2,1),
           (1,2),(2,2),(3,2),(0,3),(1,3),(3,3),(3,4),(0,5),(1,5)]
S = 3000000000
L = [387067116,242804735,75325803,-2504710,-15073611,-6585939,
     1576847,658826,0,189884,0,75379,0,0,0]
U = [391824266,242099456,76262733,-3298146,-15978530,-5907256,
     461805,0,-890071,-350443,-252879,0,-6858,-14377,-593]
def f(x): return x**3+x*x-6*x-3
def values(x):
    y=f(x)
    d=[3,3*x,3*(x*x-4),3*(3-x-x*x)-y]
    p=[1,y,y*y-4]
    for k in range(3,6):
        p.append(y*p[-1]-3*p[-2])
    return [d[i]*p[k] for i,k in indices]
def dot(a,b):
    assert len(a)==len(b)
    return sum(u*v for u,v in zip(a,b))

# Construct integer coefficients by Newton forward differences.
n=16
def polynomial(row):
    a=[dot(row,values(x)) for x in range(n+1)]
    p=[0]*(n+1)
    prod=[1]
    for i in range(n+1):
        assert a[0]%factorial(i)==0
        for j,u in enumerate(prod):
            p[j]+=u*(a[0]//factorial(i))
        prod=[w-i*v for w,v in zip([0]+prod,prod+[0])]
        a=[v-u for u,v in zip(a,a[1:])]
    for x in range(-n,1):
        assert sum(x**j*c for j,c in enumerate(p))==dot(row,values(x))
    return p

def certify(p,a,b,h,sign,D=1000000,depth=0):
    # Coefficients of (D(1+t))^n sign*(P((a+bt)/(D(1+t)))-h*S).
    c=[0]*(n+1)
    for j,r in enumerate(p):
        if j==0:r-=h*S
        for i in range(j+1):
            tmp=sign*r*D**(n-j)*comb(j,i)*a**(j-i)*b**i
            for k in range(n-j+1):
                c[i+k]+=tmp*comb(n-j,k)
    assert c[0]>0 and c[n]>0 and depth<25, (a,b,D,c[0]//D**n,c[n]//D**n)
    if min(c)>0:
        return 1,min(u//(D**n*comb(n,i)) for i,u in enumerate(c))
    left=certify(p,2*a,a+b,h,sign,2*D,depth+1)
    right=certify(p,a+b,2*b,h,sign,2*D,depth+1)
    return left[0]+right[0],min(left[1],right[1])

def main():
    exact=[3*x for x in (48,-4,-12,-4,-16,-48)]
    lower=[-[3,12,36,92][i]*4*3**(k-1) for i,k in indices[6:]]
    upper=[3*(6*49-4*12)]+lower[1:]
    assert min(L[6:])>=0 and U[6]>=0 and max(U[7:])<=0
    lo=dot(L,exact+lower)
    hi=dot(U,exact+upper)
    print('trace bounds',lo,hi,'scale',S)
    assert 17*S < lo < hi < 18*S
    bands=[(-3064435,-2285142,0),(-1221877,172481,0),(1891954,2507019,1)]
    D=1000000
    for a,b,h in bands:
        def F(x):return x**3+D*x*x-6*D*D*x-3*D**3
        assert min(F(a),F(b)) < -4*D**3 and max(F(a),F(b)) > 4*D**3
    for row,s in [(L,-1),(U,1)]:
        p=polynomial(row)
        for a,b,h in bands:
            print(s,a,b,certify(p,a,b,h,s))

if __name__=='__main__':main()
