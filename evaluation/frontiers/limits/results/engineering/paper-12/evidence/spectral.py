"""Exact integer certificates on three continuous spectral intervals."""
from math import comb

# Each row gives c_0,...,c_6,c_-,c_+,c_A,c_D.
# The constant term is increased by PAD before verification.
ONE = 10**10
PAD = 2_000_000
rows = [
    [219307317,708989482,77727179,-822146683,267106778,60629143,-24544048,-ONE,0,0,0],
    [699935,46475050,773903610,271165359,-499377145,979611,43393621,ONE,0,0,0],
    [983679021,3420383619,2926705547,-426105648,-588984719,29925233,36620700,0,-ONE,0,0],
    [0,-540519002,-1311004201,-916385247,-55902332,113985464,24287839,0,ONE,0,0],
    [276758367,1879278169,3581739435,904161924,-1218547932,-55022658,88467565,19575056758,-ONE,0,0],
    [1014629864,3662090304,3047214941,-761332396,-511222964,56359720,29622369,-4498221437,-ONE,0,-1600508],
    [471545119,1973894328,2287976836,273853172,-360579619,-39759347,14791288,1330346255,-ONE,14124289,-2912106]
]
def product(a,b):
    c=[0]*(len(a)+len(b)-1)
    for j,u in enumerate(a):
        for k,v in enumerate(b):
            c[j+k]+=u*v
    return c
F=[-3,-6,1,1]
XF2=product([0,1],product(F,F))
F3=product(F,product(F,F))
def polynomial(row,band):
    p=row[:7]+[0]*3
    p[0]+=row[7]*(band==0)+row[8]*(band==2)
    for i,c in enumerate(XF2): p[i]+=row[9]*c
    for i,c in enumerate(F3): p[i]+=row[10]*c
    return p

def cover(p,l,r,d,level=0):
    # For 0<=t<=1, evaluate d^9 P((l+(r-l)t)/d) by expanding its
    # coefficients in t. Each nonconstant term is >= min(0,coefficient).
    assert l<r and d>0 and level<25
    lower=0
    for j in range(10):
        v=(r-l)**j * sum(p[k]*comb(k,j)*l**(k-j)*d**(9-k) for k in range(j,10))
        lower+=v if j==0 else min(0,v)
    if lower>=0: return 1
    return cover(p,2*l,l+r,2*d,level+1)+cover(p,l+r,2*r,2*d,level+1)

def upper(row,a,n,p):
    # Bound the sum of the certified function over the 49 eigenvalues.
    assert row[9]>=0 and row[10]<=0
    moments=[49,-4,184,-64,1144,-1024,7804+2*a,n,p,200-8*a-36,-27]
    return sum(c*m for c,m in zip(row,moments))

def main():
    if not __debug__: raise ValueError('enable assertions')
    d=10_000_000
    assert 24494897**2<6*d*d<24494898**2
    boxes=[(-3*d,-24494897),(-d,0),(2*d,24494898)]
    data=[(0,24,13,0),(0,24,10,0),(0,24,0,19),(0,24,0,17),
          (0,24,11,18),(0,12,12,18),(12,24,12,18)]
    assert len(data)==len(rows)
    for i,(coefs,(start,end,n,p)) in enumerate(zip(rows,data),1):
        row=coefs.copy()
        assert len(row)==11
        row[0]+=PAD
        boxes_used=[cover(polynomial(row,j),l,r,d) for j,(l,r) in enumerate(boxes)]
        if i<=4: assert row[7:9]==[[-ONE,0],[ONE,0],[0,-ONE],[0,ONE]][i-1]
        worst=max(upper(row,a,n,p) for a in (start,end))
        print('row',i,'subintervals',boxes_used,'upper',worst)
        assert worst<0
    print('PASS')

if __name__=='__main__': main()
