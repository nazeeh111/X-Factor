"""Outward enclosures for the one-dimensional bounds in Part II of report.md."""
from verify import I, S, P, interval, decay

def root(fn,left,right):
    l,r=interval(left).l,interval(right).u
    assert fn(I(l,l))<0 and fn(I(r,r))>0
    for i in range(140):
        j=(l+r)//2
        value=fn(I(j,j))
        if value<0: l=j
        elif value>0: r=j
        else: break
    assert r-l<10**(P-35)
    return I(l,r)

def H(p): return 1+p+3/decay(p)
def psi(p): return p/(1+3/decay(p))

if not __debug__: raise RuntimeError('Enable assertions')
theta=root(lambda p:3*p-decay(1+p),'.1','.12')
print('theta',theta,'hot supremum',theta/(1+theta))
assert theta<interval('1/9')
for h0,above in [('.063001903',True),('.063001904',False)]:
    h=interval(h0)
    assert h*H(interval('1.4'))<1
    p=root(lambda p:psi(h*H(p))-psi(p),'1.3','1.4')
    X=H(p)
    u=h*X
    G=1-(X-u)*decay(p-u)/(1+3/decay(u))
    print('h',h0,'p',p,'X',X,'optimal c',p/X,'G supremum',G)
    assert (G>'.01') if above else (G<'.01')
p=root(lambda p:H(p)-6,'.01','1')
g=(1-(1+p)*decay(p))/4
print('compact supremum',g,'at limiting c',p/6)
assert g>'.01692346' and g<'.01692347'
p=root(lambda p:interval('.96')-(1+p)*decay(p),'.01','1')
print('infimal span at 1 percent gain',H(p))
