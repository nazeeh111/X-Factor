"""Exact integer verification of the spectral certificate. No input files."""
from math import comb

S = 1000000
# Columns: I, A, E, B, AB, EB, AB^2, EB^2, QB^2, B^3, AB^3.
L = (386000, 236736, 73101, -2479, -15057, -6535, 1504, 642, 0, 0, 0)
U = (388460, 236756, 72765, -2413, -14262, -5963, 512, 0, -820, -47, -241)
# Expanded polynomials, ascending powers, padded to degree ten.
PL = (-499,61029,189591,162270,-1156,-39771,-6622,2788,642,0,0)
PU = (12212,88457,232198,232099,17251,-93566,-24100,14281,4294,-770,-241)

def dot(a,b):
    assert len(a)==len(b)
    return sum(u*v for u,v in zip(a,b))

def basis(x):
    e=x*x-4
    q=3-x-x*x
    y=x**3+x*x-6*x-3
    return (1,x,e,y,x*y,e*y,x*y*y,e*y*y,q*y*y,y**3,x*y**3)

def check_expansion(row,p):
    # Difference has degree <=10 and vanishes at 11 distinct integers.
    for x in range(-5,6):
        assert dot(row,basis(x)) == sum(v*x**j for j,v in enumerate(p))

def interval(p,sign,a,b,chi):
    # Coefficients of [100(1+t)]^10 times
    # sign*(p((a+bt)/(100(1+t)))-chi*S).
    c=[0]*11
    for j,u in enumerate(p):
        if j==0:
            u-=S*chi
        for i in range(j+1):
            v=sign*u*100**(10-j)*comb(j,i)*a**(j-i)*b**i
            for k in range(10-j+1):
                c[i+k]+=v*comb(10-j,k)
    assert all(v>0 for v in c)
    return min(v//(100**10*comb(10,j)) for j,v in enumerate(c))

def main():
    check_expansion(L,PL)
    check_expansion(U,PU)
    exact=(49,-4,-12,-3,-12,-36)
    assert min(L[6:])>=0
    assert U[6]>=0 and max(U[7:])<=0
    other=(-4*9,-12*9,-33*9,-27,-4*27)
    lo=dot(L,exact+other)
    hi=dot(U,exact+(200-4*9,)+other[1:])
    assert 17*S < lo < hi < 18*S
    print('trace bounds',lo,hi,'scale',S)
    assert 244**2 < 6*100**2 < 245**2
    for a,b,chi in [(-300,-275,0),(-275,-244,0),(-100,-50,0),
                    (-50,0,0),(200,225,1),(225,245,1)]:
        print(a,b,interval(PL,-1,a,b,chi),interval(PU,1,a,b,chi))

if __name__=='__main__':
    main()
