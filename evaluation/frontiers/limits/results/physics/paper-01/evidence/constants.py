"""Exact rational checks for all scalar estimates in the hot-preparation proof."""
from fractions import Fraction as F
def exp_minus(x):
    # Taylor lower, upper bounds through degrees 19,20 for exp(-x)
    x=F(x)
    assert 0<=x<=3
    p=t=F(1)
    for i in range(1,20):
        t*=-x/i
        p+=t
    return p,p-t*x/20
def lo(x):return exp_minus(F(x))[0]
def hi(x):return exp_minus(F(x))[1]
# Mean energy estimates and convexity bound
assert lo('0.1')>F('.9')
assert 20*hi('1.4')-3*lo('0.1')<4
assert 30*hi('1.65')<F('6.5')
assert 1 - (2/hi('0.1')+lo('0.9'))/3<F(2,13)
# Scaled two-state quotient estimates
p=F('.279')
assert F('.25')/(1-lo('2.25'))>p
assert hi(1+p)<p
assert 9**9 < 10**10*F('.697')**9
assert F('.25')*lo('.25')>p*F('.697')
assert 10*lo('2.25')>1
assert F('.697')+hi(1)<1+lo('2.5')
assert 1+lo('.25')+lo(1)>2
# Univariate terms, with a lower bound valid on every closed grid interval
for t,goal in ((F('.1'),F('-.045')),(F('.13'),F(0))):
    vals=[]
    for i in range(250):
        a,b=F(i,1000),F(i+1,1000)
        v=t/(1-t)+a/2
        vals.append(v*(1+2*lo(b/t))-hi(1+v))
    assert min(vals)>goal
    print('t =',t,'min interval lower bound',float(min(vals)),'>',goal)
print('All rational bounds passed.')
