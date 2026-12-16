"""Exact sign and trace certificate for order 49. Run from the evidence directory
or as python3 -B -S evidence/bands49.py from the parent."""
D = 10**9
B = 10**5
L = [96022607,236185416,72659901,21718875,-15143203,-6379190,
     -2918804,1509042,686711,339368,-42990,-42990]
H = [98054719,236732691,72658223,18640965,-13814677,-5505925,
     -25143,1306573,332929,-244736,-95649]
bands = [(-306444,-228514),(-122188,17249),(189195,250702)]

def p(a):
    return a**3+B*a**2-6*B**2*a-3*B**3

def transform(c,a,b,target,sign):
    # Directly homogenize each p(x)^j*x^i term. Polynomials are in y.
    def prod(s,t):
        out = [0]*(len(s)+len(t)-1)
        for i,u in enumerate(s):
            for j,v in enumerate(t):
                out[i+j] += u*v
        return out
    def power(s,k):
        out = [1]
        for _ in range(k):
            out = prod(out,s)
        return out
    def plus(*args):
        return [sum(m*x for m,x in zip(args[::2],v)) for v in zip(*args[1::2])]
    x = [a,b]
    d = [B,B]
    f = plus(1,power(x,3),1,prod(power(x,2),d),
             -6,prod(x,power(d,2)),-3,power(d,3))
    n = len(c)-1
    ans = [0]*(n+1)
    for k,v in enumerate(c):
        term = prod(prod(power(x,k%3),power(f,k//3)),power(d,n-k))
        assert len(term)==n+1
        ans = plus(1,ans,sign*(v-(target if k==0 else 0)),term)
    return ans

def trace(q):
    # Constant, R,U,V, T,W,Y in the text.
    a,b,c,d,e,f,g,h,i,j,k,l = q+[0]*(12-len(q))
    fixed = [48,-4,180,-4,-16,-64,-16,-64,-256,-64,-256,-1024]
    return (sum(x*y for x,y in zip(q,fixed)),g+4*i,h,i,j+4*l,k,l)

def verify(q,sign):
    for j,(a,b) in enumerate(bands):
        s = (-1)**j
        assert s*p(a)<-4*B**3 and s*p(b)>4*B**3
        target = D if j==2 else 0
        data = []
        def split(lo,hi):
            r = min(transform(q,lo,hi,target,sign))
            if r>0:
                data.append((hi,r//B**(len(q)-1)))
            else:
                assert lo+1<hi, (lo,hi,r)
                mid=(lo+hi)//2
                split(lo,mid)
                split(mid,hi)
        split(a,b)
        print('band',j,'right endpoints and scaled floor minima',data)

if __name__=='__main__':
    for poly,s in [(L,-1),(H,1)]:
        print('trace',trace(poly))
        verify(poly,s)
    c,*v=trace(L)
    assert v==[-4*42990,1509042,686711,167408,-42990,-42990]
    lo=c-42990*52*49
    c,*v=trace(H)
    assert v==[1306573,1306573,332929,-244736,-95649,0]
    hi=c+(1306573-332929)*10*49+332929*16*49
    print('lower and upper',lo,hi)
    assert 17*D<lo<hi<18*D
