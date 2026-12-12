"""Falsify the R05 endpoint-only proposal by exact primal-dual pairs on both slices."""
from pathlib import Path
from fractions import Fraction as Q
import json
import derive05 as g
from grading_checks import grade
def multiply(C,t):
    return [x-t*y for x,y in zip([0]+C,C+[0])]
def positive(C,l,h):
    # Consume a single or double root at a specified contact then bound the residual quadratic.
    if len(C)>3:raise AssertionError('degree')
    pts=[l,h]
    if len(C)==3 and C[2]>0:
        v=-C[1]/(2*C[2])
        if l<v<h:pts.append(v)
    return min(sum(u*t**i for i,u in enumerate(C)) for t in pts)>0
def sign_cert(C,nodes,mid,orientation):
    for lo,hi,label in [(-6,-2,0),(2,6,1)]:
        R=[orientation*(c-label*(i==0)) for i,c in enumerate(C)]
        for z in list(nodes)+[mid]:
            if lo<=z<=hi:
                M=R.copy()
                out=[M[-1]]
                for c in M[-2:0:-1]:out.insert(0,c+z*out[0])
                assert multiply(out,z)==R
                R=out if z!=hi else [-x for x in out]
        assert positive(R,lo,hi)
def solve(z,low):
    contact=[-6,-2 if low else 2,6];G=[Q(1)]
    for v in contact:G=multiply(G,v)
    m=[u+v*z for u,v in zip(g.a,g.b)]
    mid=sum(x*y for x,y in zip(G,m[1:]))/sum(x*y for x,y in zip(G,m))
    s=sorted(contact+[mid])
    W=g.solve([[x**j for x in s] for j in range(4)],m[:4])
    assert all(2<=abs(x)<=6 for x in s) and min(W)>0
    assert all(sum(w*x**i for x,w in zip(s,W))==u for i,u in enumerate(m))
    P=g.dual(s,z,[mid])
    H=sum(w for w,x in zip(W,s) if x>0)
    assert H==sum(c*x for c,x in zip(P,m))
    sign_cert(P,s,mid,-1 if low else 1)
    return H,z,[[*g.rational(x+6),*g.rational(w)] for x,w in zip(s,W)],g.integral(g.ordinary(P))
opt=json.loads(Path(__file__).with_name('check05.json').read_bytes())
endpoint={k:opt[k] for k in ('variance','old','poly','gap')}
for low in (True,False):
    name='low' if low else 'high'
    side=name[:2]
    values=[solve(z,low) for z in [Q(-1),Q(1)]]
    print(name,[(str(z),str(h)) for h,z,*rest in values])
    H,z,mix,dual=(min if low else max)(values)
    endpoint[name]=g.rational(H)
    endpoint['z'+side]=g.rational(z)
    endpoint['mix'+side]=mix
    endpoint['d'+side]=dual
    gap=Q(*opt[name])-H
    if low:assert gap==0
    else:assert gap>0
    print('full minus endpoint optimum',gap)
answer=grade('R05',endpoint)
print('endpoint-only scientific score',answer)
assert not answer['complete'] and not answer['checks']['s05'] and not answer['checks']['s11']
