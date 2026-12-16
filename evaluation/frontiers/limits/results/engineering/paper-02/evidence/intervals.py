"""Exact degree-six polynomial certificates on three rational intervals."""
from fractions import Fraction as F
from math import comb

# Polynomials represented by lists in increasing order of powers.
def add(*pp):
    return [sum(p[j] for p in pp if j<len(p)) for j in range(max(map(len,pp)))]
def scale(k,p):
    return [k*x for x in p]
def mul(p,q):
    r=[F(0)]*(len(p)+len(q)-1)
    for i,x in enumerate(p):
        for j,y in enumerate(q):
            r[i+j]+=x*y
    return r
def square(p):
    return mul(p,p)

f=[-3,-6,1,1]
def approx(t):
    d=3*t*t+2*t-6
    h=(1+3*t)/d
    q=[t*t+t-6,1+t,1]
    return scale(1/(d*d),mul([1+2*h*t,-2*h],square(q)))

a=approx(F('-2.77338741165064'))
c=approx(F('2.25341803958785'))
moments=[49,-4,184,-64,1144,-1024]
# tr f(A)^2 on the nonconstant space is 141. This fixes the sixth moment.
moments.append(141-sum(x*y for x,y in zip(square(f),moments)))
assert len(square(f))==7 and square(f)[6]==1
def tr(p):
    assert len(p)<=7
    return sum(x*y for x,y in zip(p,moments))
assert tr(square(f))==141
err=[F('0.00001')]
# lower bound for C; lower bound for A - .70 C; upper for C + .53 A
L=add(c,scale(F('-.0038'),square(f)),scale(-1,err))
M=add(a,scale(F('-.70'),c),scale(F('-.0064'),square(f)),scale(-1,err))
H=add(c,scale(F('.53'),a),scale(F('.0038'),square(f)),err)
def certify(p,l,r,depth=0):
    # Substitute x=l+(r-l)y and convert power coefficients s_i to
    # Bernstein coefficients b_j on y in [0,1].
    n=len(p)-1
    s=[(r-l)**i*sum(p[j]*comb(j,i)*l**(j-i) for j in range(i,n+1)) for i in range(n+1)]
    b=[sum(s[i]*F(comb(j,i),comb(n,i)) for i in range(j+1)) for j in range(n+1)]
    if min(b)>=0:
        return 1
    assert depth<20 and b[0]>=0 and b[-1]>=0
    m=(l+r)/2
    return certify(p,l,m,depth+1)+certify(p,m,r,depth+1)

for l,r,u,v in [(F(-3),F('-2.449'),1,0),(F(-1),F(0),0,0),(F(2),F('2.45'),0,1)]:
    tests=[add([v],scale(-1,L)),add([u-F('.7')*v],scale(-1,M)),add(H,[-v-F('.53')*u])]
    print('interval',l,r,'pieces',*[certify(p,l,r) for p in tests])
for title,p in [('L',L),('M',M),('H',H)]:
    t=tr(p)
    print('trace',title,'in units 1/1000000 between',t*1000000//1,t*1000000//1+1)
print('moments',*moments)
assert tr(L)>17
assert tr(M)+F('.7')*18>11
assert tr(H)<18+F('.53')*12
print('No integral eigenvalue counts satisfy all three inequalities.')
