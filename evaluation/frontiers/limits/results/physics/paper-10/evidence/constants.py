"""Exact scalar bounds in the sharp threshold proof. Python 3.8+, no packages."""
from fractions import Fraction as F
from functools import lru_cache

@lru_cache(None)
def exp_minus(x):
    # Taylor lower and upper bounds through degrees 19 and 20 for exp(-x)
    x=F(x)
    assert 0<=x<=3
    p=t=F(1)
    for i in range(1,20):
        t*=-x/i
        p+=t
    return p,p-t*x/20
def lo(x):return exp_minus(F(x))[0]
def hi(x):return exp_minus(F(x))[1]

# Bracket the sharp threshold in h, and bound the scaled parameter u.
a,b=F('.09899157811385'),F('.09899157811386')
assert 3*a/(1-a)<lo(1/(1-a))
assert 3*b/(1-b)>hi(1/(1-b))
u0,u1=F('.109'),F(1,9)
assert u0<a/(1-a)<b/(1-b)<u1
# Find a bracket for the six-unit threshold by rational bisection.
left,right=F(0),F('.1')
for _ in range(45):
    mid=(left+right)/2
    if (5-6*mid)*lo(6*mid)>3:left=mid
    else:
        assert (5-6*mid)*hi(6*mid)<3
        right=mid
assert F(".07042223501749")<left<right<F(".07042223501751")
print('six-unit threshold bracket (rounded)',float(left),float(right))

# Scaled thermal mean and first-component estimates
assert -F('2.1')*lo('.1')+6*hi(2*u0)<3
assert -2*lo(2*u1)+6*hi(3*u0)<4
assert 9*hi(5*u0)<6
assert (1-lo('.9'))/F('2.7')<F(1,4)

# Scalar bounds used when the third component is negative
assert F('1.8')/(1-hi('1.8'))<F('2.16')
assert lo(2)>F('.135')
assert 1+2*lo('.2')>F('2.6')
assert F('.135')/(1+2*F('.135'))>F('.09')
assert lo('.1')>F('.9')
for r in [F(0),F('.9')]:
    assert F('.9')*(F('.9')+r/2)>F('.53')*(F('1.09')+F('1.3')*r)

# D(v), using a lower bound for s at the left endpoint, then
# monotonicity of s and the decreasing exponential over the whole interval.
def s_lower(a):
    if a==0:return F(1)
    return a/(1-lo(a))
near=[];far=[]
for i in range(260):
    a,b=F(i,100),F(i+1,100)
    s=F((10**6*s_lower(a))//1,10**6) # round down
    D=3*hi(u0*(s-1))-s*(1+2*lo((1+u1)*b))
    (near if i<180 else far).append(D)
assert 3*hi(u0*F('1.6'))<F('2.6')
for label,values,limit in [
        ('D, 0 to 1.8',near,F(".223")),('D, 1.8 to 2.6',far,F("-.088"))]:
    assert max(values)<limit, (label,float(max(values)))
    print(label, 'max upper bound (rounded)',float(max(values)),'<',limit)

# Quantitative exclusions for G >= 0.01
C=F('1.025')
center=F('.42')
v0,v1=F('2.423'),F('2.4231')
assert (v0-1)**2<1+C<(v1-1)**2
assert center**2+6*v1*hi(center+v0)<C
limit=F('.01005')
T,h=F('.09899157811386'),F('.08585')
r=(T-h)/T
tail=sum(r**k/k for k in range(2,9)) + r**9/(9*(1-r))
bound=(T-h)**2/(2*(1-T)**2)+C*tail
assert bound<limit
print('log gain upper bound at h >= .08585 (rounded)',float(bound))
for z,T,h in [(F(6),F('.070423'),F('.026')),(F('5.16'),F('.05076'),F(0))]:
    assert T<F('.0989') and z*T*(1-T)<1
    assert ((1-T)*z-1)*hi(z*T)<3
    bound=(T-h)**2/2*(1/(1-T)**2+z*z/4)
    assert bound<limit
    print('log gain upper bound for z <=',z,'h >=',h,'(rounded)',float(bound))
print('All rational checks passed.')
