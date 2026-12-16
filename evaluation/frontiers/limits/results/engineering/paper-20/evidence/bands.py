"""Exact arithmetic certificate for the order-50 spectral contradiction."""
from math import comb

S = 10**6
# Coefficient i multiplies x**(i%3) * (x**3+x**2-6*x-3)**(i//3)
L = [93000,236733,73112,23684,-15051,-6542,-2552,1507,638]
H = [97700,236766,72777,21337,-14232,-5959,-2346,1339,782,-61,-229]
cuts = [(-300,-270,-244),(-100,-50,0),(200,225,245)]

def mul(a,b):
    v = [0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            v[i+j] += x*y
    return v

def expand(q):
    v = [0]*len(q)
    power = [1]
    for k,c in enumerate(q):
        if k and k%3==0:
            power = mul(power,[-3,-6,1,1])
        for i,w in enumerate(power):
            v[i+k%3] += c*w
    return v

def transform(q,a,b,t,sgn):
    # [100(1+y)]^n sgn*(q((a+by)/(100(1+y)))-t)
    v = expand(q)
    v[0] -= t
    n = len(v)-1
    z = [0]*(n+1)
    for i,c in enumerate(v):
        for j in range(i+1):
            for k in range(n-i+1):
                z[j+k] += (sgn*c*100**(n-i)*comb(i,j)*a**(i-j)*b**j*comb(n-i,k))
    return z

# (constant,R,U,V,T,W) for sums over the orthogonal complement of 1
moments = [(49,0,0,0,0,0),(-4,0,0,0,0,0),(184,0,0,0,0,0),
           (-3,0,0,0,0,0),(-12,0,0,0,0,0),(-48,0,0,0,0,0),
           (-9,1,0,0,0,0),(-36,0,1,0,0,0),(-144,4,0,1,0,0),
           (-27,0,0,0,1,0),(-108,0,0,0,0,1)]
def trace(q):
    return [sum(c*m[j] for c,m in zip(q,moments)) for j in range(6)]

def main():
    assert 244**2 < 6*100**2 < 245**2
    for q,sgn in [(L,-1),(H,1)]:
        print('power coefficients',expand(q))
        print('trace',trace(q))
        minima = []
        for a,b,c in cuts:
            for lo,hi in [(a,b),(b,c)]:
                coeff = transform(q,lo,hi,S if lo>=200 else 0,sgn)
                minima.append(min(coeff)//100**(len(q)-1))
        print('scaled minimum coefficients rounded down',minima)
        assert min(minima)>0
    assert trace(L)==[17363096,0,1507,638,0,0]
    assert trace(H)==[17510690,782,1339,782,-61,-229]
    lo = trace(L)[0]
    hi = trace(H)[0] + 782*450 + (1339-782)*200
    print(lo,hi)
    assert 17*S < lo < hi < 18*S
if __name__=='__main__':
    main()
