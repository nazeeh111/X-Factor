"""Independent exact endpoint arithmetic, plus adversarial rational diagrams."""
from fractions import Fraction as R
from math import floor,ceil,isqrt
from itertools import product
def need(name,x):
    assert x>0,(name,x)
    print(name,x)
# Cheap rational envelope checks, one at the extremal depth per branch.
t=R(229)
def cost(b):
    b=R(b)
    return (b*b*(2*t+1+b)/8+(t+b)/12)/(t*t)
def density(b):
    b=R(b)
    return 1+3*b/t+(b*b/4+2*b)/(t*t)
need('02 density',R('1.14')-density(10))
need('02 bootstrap',1-120/(R('.87')*227))
need('02 coefficient',R(3*109,224)-R('1.45'))
need('02 theta>=1',R(1,12)-14/t-10/(4*t)-110/(8*t*t)-(R(1,2)+1/t)/(12*t))
for b,rhs,k in [(2,R(1,6),R('15.5')),(R(3,2),R(1,9),R('15.5')),
                (R(4,3),R('0.12'),R('19.25')),(R(9,8),R('0.29'),14+R(3,16)*t)]:
    need('02 block '+str(b),rhs-cost(b)-k*b/t)
need('02 small theta density',R('1.02')-density(R('1.018')))
need('02 small theta error',R('.071')-16/t-12/(t*t))
for n,x in ((0,R(1,10)),(0,R(1,2)),(0,1),(1,0),(1,R(1,2)),(1,1)):
    need('02 small theta endpoint',R('1.45')*(n+x)-R('1.02')*n-R('1.018')*(max(0,2*x-1)+R('.071'))-R('.054'))
for Q in range(11,257):
    twice=2*Q+1-3*(isqrt(4*Q-1)+1)
    assert twice>0 and (Q<40 or twice>=Q)
need('06 AP',255-2*16-R('.87')*256)
need('06 A',R('1.03')-R('.87')*256/(R('.87')*256-6))
for r,h in ((2,R('3.4')),(4,R(17))):
    need('06 wide '+str(r),1-R(5,3*r)-(28+R(5,4)*h+h*h/(3*r))/248)
need('06 moderate bracket',5-R('3.2')*(1+R(1,4*127))-R('3.2')**2*(1+R(1,127))/6)
need('06 moderate margin',R(1,3)-R(39,127))
for z in (R(1,4),R(1,2),R(1)):
    need('06 few skips '+str(z),R('2.9')*z-R('2.05')*(max(0,2*z-1)+R('.06'))-R(24,127))
need('06 last skip',R('2.1')-2*(1+R(3,127))*256*255/R('254.9')**2)
# 07 all finite rank cases and small-denominator exceptions.
for n in range(10,107):
    for r in range(2,n+5):
        v=sum((i%r)*(n-i) for i in range(n))
        assert 12*v>=n*(n-1)*(r+1)
for h in range(2,500):
    j=3*h//4
    assert 25*j*(j+1)>=12*h*h
need('08 depth',R(66*67,2)-1800)
need('09 width',7*435-66*46)
need('11 A',R(23*24,2)-6*45)
need('11 B',R(71*72,2)-29*88)
need('14 harmonic',R(17,5)-sum(R(1,h) for h in range(1,17)))
need('14 width',R(5*54**2,34)-17-6*62)
need('14 packing',R(3,4)*R('120.5')**2*R('.87')-R('.57')*128*128)
need('14 rounding',R('.52')-R(128**2+5*128+2,2*128**2))
for x in (R('.2'),1):
    need('14 endpoint',R('.57')*x-R('.048')-R('.52')*(R('.13')+R('.87')*x)**2)
n=200
for x in (R(2),R(7),R(n,2)):
    need('19 phi '+str(x),n*(R(1,4)-1/(4*x)-1/(8*x*x))-5*x/12-(17 if x<=7 else 5))
need('19 area small w',R(3*(n-11)**2*(n-2),4*n)-6-R('.65')*n*n)
need('19 area large w',R(3*(n-11)**2,4)-12-R('.60')*n*n)
need('19 area first skip',R((n-1)**2,36)-6-4*n)
# Exact rational rows on either side of critical transitions.
def lengths(U,B):
    a,b=U.as_integer_ratio();u,v=B.as_integer_ratio()
    return [(a*v-j*b*u+b*v-1)//(b*v) for j in range(ceil(U/B))]
tests=0
for Q in (231,232,255,256,257,509,1025):
    eps=R(1,Q*Q)
    offsets={eps,R('0.1'),R('0.2'),R('0.25'),R('0.5'),1-eps,R(1),1+eps,R('1.09'),R('1.9'),R('3.9')}
    for z in offsets:
        U=Q-z
        for y in (R(1,3),R(1,2),R(3,4),R(1),R(3),R(4),R(5),R(8),R(9),R(40),U-1,4/U,
                  *(t/(U-t) for t in (R(1),R(2),R(3),R(4),2-z%1,3-z%1))):
            for B in (1+y-eps,1+y,1+y+eps):
                if not 1<B<U:continue
                seq=lengths(U,B)
                assert all(h>0 for h in seq)
                F=sum(h*(3*h-2*Q-1)//2 for h in seq)
                if B<10 and z<min(2,1+12*B/(R('.87')*U)):
                    assert F>=0 or F+R('1.45')*z*U**2/(2*B)>6*U
                    if z<=R('.1') and (B-1)*U<4:assert F>=0
                if Q>=256 and z<min(8,1+12*B/Q):
                    assert F>=0 or 4*B*F+3*z*U**2/(1+3*z/Q)>=24*B*U
                if Q>=129 and z<=1 and B<1/R('.87'):
                    # Sum the coefficients in the ordered-pair identity directly.
                    delta=1-1/B
                    f=[floor(delta*j+z/B) for j in range(Q+1)]
                    assert sum((3*j-1-2*Q)*f[j] for j in range(1,Q+1))==F
                    if z<=R('.2'):assert F>=0
                tests+=1
print('fractional diagrams',tests)
# Missing-start transformation of 19. Check the transitions at w=2,7,
# beta=2 and beta=3. The smooth bound before subtracting skips is tested.
tests=0
for n in (200,201,211,256,409):
    for x in (R(1),R(2),R(7),R(n,2),R(2*n,3),R(n-1)):
        for delta in (-1,0,1):
            w=x+R(delta,n*n)
            beta=n/(n-w)
            if beta>=n-1:continue
            for r in (R(0),R(1,n),R(1,3),R(1,2),R(n-1,n),(-w)%1):
                starts=[floor(r+j*beta) for j in range(ceil((n-r)/beta))]
                F=sum((n-i)*(n-1-3*i)//2 for i in starts)
                B=F+r*sum(n-i for i in starts)
                if beta>=2:
                    assert B>=n*n*(R(1,4)-5/(12*beta))-4*n
                else:
                    missing=[ceil((j-r)*n/w+r)-1 for j in range(1,floor(w+r)+1)]
                    assert sorted(starts+[i for i in missing if i<n])==list(range(n))
                    if w>=2:
                        assert B>=n*n*(R(1,4)-1/(4*w)-1/(8*w*w)-5*w/(12*n))-5*n
                    elif (n-2)*beta+r>=n-1:assert B>=0
                tests+=1
print('complement grids',tests)
# Nondegeneracy and low-depth/large-depth examples, by direct distinct values.
def explicit(m,a,b,c):
    seen={0}
    for g in (m,a,b):
        assert g not in seen
        seen={x for y in seen for x in range(y,c+m,g)}
    assert c-1 not in seen
    L=sum(x<c for x in seen)
    D=len(seen)-L
    return L,D,3*L+ceil(R(c,m))*(m-D)-c
for d in range(1,7):
    for q in range(4,25):
        e=q*d+1;m=q*e+2
        assert explicit(m,m+d,m+e,q*m)[-1]==0
        m=100*q**3+1
        assert explicit(m,m+d,2*m+e,q*m-1)[-1]==1+(q+1)//2*((q+1)//2+1)//2
        e=100*q;m=(q-1)*e
        assert explicit(m,m+d,m+e,q*m-1)[-1]==3*(q-1)+1
        m=100*(q+1)
        L,D,E=explicit(m,m+d,8*m//5,q*m-m//10)
        assert E>=0 and L>12
    assert explicit(224,224+d,288,1120)==(34,19,7)
    assert explicit(100,100+d,150,426)==((21,9,92) if d==6 else (21,10,87))
print('explicit families passed')
