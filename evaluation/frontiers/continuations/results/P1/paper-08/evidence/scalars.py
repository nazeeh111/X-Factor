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
assert lower(R(485,10500))*R('.956')>1
assert upper(R(9495,9500))*R('.36')<1
print("Scaled conductance enclosure verified")

# A stronger uniform analytical comparison.
assert lower(R(5,105))>R('1.047')
assert lower(R(5,100)*(1/R('.785')-1/R('9.5')))*R('.944')>1
assert R(1,3)-R(13,113)<R('.219')
assert R(1,2)+R('.056')/3/(R('2.016')*R('.219'))>R('.54')
assert 1+1/R('1.016')+1/R('1.113')>R('2.88')
assert R('.056')/3*R('2.88')>R('.05')
assert 3*R('.219')*R('1.46')*(R('1.32')*R('1.016')+R('.32'))/R('2.32')<R('.69')
assert 3-R('.956')*R('3.016')>0
for k in range(854,956):
    a=R(k,1000)
    gap2=(R('.64')*R('2.113'))**2-4*(R('1.047')-(a+R('.001'))*R('1.016'))*(a-R('.446')*R('1.113'))
    trace=2*a+R('1.36')*R('2.047')
    assert trace**2 > R('3.5')**2*gap2

assert -R('.854')*R('1.98')+R('.49')*R('2.603')+R('.446')*R('1.49')*R('.623')<0
assert lower(R('.125')*(1/R('.785')-1/R('9.5')))*R('.865')>1
assert R(1,2)+R('.135')/3/(R('2.016')*R('.219'))>R('.60')
assert R('.135')/3*R('2.88')>R('.129')
assert 3*R('.219')*R('1.4')*(R('1.32')*R('1.016')+R('.32'))/R('2.32')<R('.665')
for d in [R('.5'),R('1.015')]:
    e=R('.125')
    a=1/R('.775')
    b=4
    h=1/lower(a*e)
    c=1/upper(b*e)
    g=1/lower(a*d)
    G=1/upper(a*d)
    B=1/lower(b*d)
    assert h-c+g-1/upper(b*d)<R('1.25')*(G-B+G*c-B*h)

def test(p,large):
    for k in range(500):
        lo,hi=R(k,500),R(k+1,500)
        b=R('1.366' if large else '1.25')
        rmax=R('1.49')*hi*b/(R('1.49')-b+hi*b)
        if rmax<=1:continue
        z=-R('.32')+R('2.32')*lo*R('.92' if large else '.86')/(R('1.40' if large else '1.46')+lo*R('.92' if large else '.86'))
        a=(1+z)/(1+(1-z)*R('1.016'))
        n=1000
        l,u=0,n
        while u-l>1:
            mid=(u+l)//2
            if R(mid,n)**4 < hi:l=mid
            else:u=mid
        h=hi*R(u,n)*(R('.665' if large else '.69')*(1-lo)-R('.129' if large else '.05')*lo)
        if h<=0:continue
        y=max(0,1-h/(1-a))
        if (1-h)**p-y**p <= (1-1/rmax)*(1-y**p):return False
    return True
assert test(12,False) and test(12,True)
print("Orders through 13 verified")
