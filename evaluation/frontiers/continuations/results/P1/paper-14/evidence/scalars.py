"""Exact rational checks for the low-order theorem."""
from fractions import Fraction as R
def upper(x):
    term = s = R(1)
    for k in range(1,21):
        term *= x/k
        s += term
    return s+term*x/21/(1-x/22)
def lower(x):
    return sum((x**k/fact(k) for k in range(21)),R(0))
def fact(k):
    return 1 if k==0 else k*fact(k-1)
assert upper(R(15,950)) < R('1.016')
assert upper(R(1015,9500)) < R('1.113')
assert upper(R(1495,9500))*R('.854') < 1
assert lower(R(8485,10500))*R('.446') > 1
z,L,M=map(R,['.32','1.016','1.113'])
assert R('.854')*(1+2*z)-(1+z)*(M-z)-R('.446')*z*((1+z)*L+M)>0
assert upper(R(25,95))*R('.76')<1
assert upper(R(1015,9500))*R('.89')<1
assert upper(R(105,95))*R('.33')<1
assert lower(R(1005,10500))*R('.91')>1
assert 2*(R('.76')+R('.89')+R('.33'))>3*(R('.91')-R('.33'))*(1+M)
assert 3*(R(1,3)-R(13,113))*((1+z)*L+z)/4<R('.28')
assert R('.72')*(1-z)/(1+(1+z)*L)>R('.2')
assert R('.72')*R('.844')/(1+R('1.156')*L)>R('.268')
v,b,r=R('1.45'),R('1.366'),R('.2')
assert 1-1/b < R('.268')
assert 1-(v-b+r*b)/(r*v*b)<R('.2')
print("All low-order inequalities verified")
