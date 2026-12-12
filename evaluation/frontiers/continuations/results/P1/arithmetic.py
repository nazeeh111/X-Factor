"""Independent exact tests for analytic estimates in the P1 reports."""
from fractions import Fraction as R
def row(s):
    return list(map(R,s.split()))
def exp(x):
    if x<0:
        b,t=exp(-x)
        return 1/t,1/b
    a=b=R(1)
    for i in range(1,41):
        a*=x/i
        b+=a
    return b,b+a*x/41/(1-x/42)
def verify():
    for line in ['.15 9.5 1 1.016','1.015 9.5 1 1.113','.5 10.5 1.048 1.113','-2.5 9.5 .768 1','-1.005 10.5 .89 .91','-1.015 9.5 .89 .91','-10.5 9.5 .33 .405','-9.5 10.5 .33 .405','-1.495 9.5 .854 1','-9.495 9.5 .36 .446','-8.485 10.5 .36 .446','-.15 .775 .82 1']:
        a,b,c,d=row(line)
        lo,hi=exp(a/b)
        assert c<lo<=hi<d,line
    L,M,B=row('1.016 1.113 1.366')
    for t,y in [row('.15 9.5'),row('1.015 9.5')]:
        x=t/y
        assert 1+x+x*x/(2*(1-x/3))<(L if t<R(1) else M)
    for s in ['1 1.16 -.15','1.16 1.24 -.03','1.24 1.366 .09']:
        a,b,u=row(s)
        assert -R('.35')+R('.85')*(a+R('.35'))/(R('.85')+R('.866')*(R('1.45')-a)/R('.084'))>u
        assert ((1+u)/(1+L*(1-u)))**2>(b-1)/b
    print('01,09 three projective strips pass')
    assert R('1.434')**2 <8*R('.266')
    assert 3*(R(1,3)-R(13,113))*R('1.642')/R('1.7')/4<R('.16')
    assert R(9,29)*(1-R('.16')/(1+R(39,113)))>1-1/B
    print('02,10 spread and cubic ratio pass')
    assert R('.33')*3*R('.219')*R('.765')*(L*R('1.35')+R('.35'))<R('.287')
    assert R('1.25')*R('.5')/B*R('.084')/R('.2')>R('.192')
    assert R('.713')*R('.842')/(1+L*R('1.158'))>1-1/B
    for n in row('1.45 2.113'):
        m=(n-R('2.113'))/(2*n-1)
        assert R('.64')*m+R('.36')+R('1.36')*R('1.048')>R('1.3')*R('.64')*(n-m)
    print('03,12 slope and decay bounds pass')
    for s in ['1 -.15 .31 .25','1.25 0 .60 .366']:
        b,a,k,m=row(s)
        Q=R('1.45')
        assert (Q-B)*(Q-a)>k*(Q-b)*(Q-R('.5'))
        assert 2*Q-B-a>k*(2*Q-b-R('.5'))
        for x in row('0 .35'):
            assert k*(b+x)*(R('.5')+x)>(a+x)*(B+x)
        assert m*(L*(1-a)-a)/(1+a)*(1+R('.66')*(L*(1-a)+R('1.114'))/(2-R('.66')*(R('1.114')-a)))<1
    print('04,11 both quadratic strips pass')
    for s in ['1 1.2 -.235 .18','1.2 1.3 -.10 .25','1.3 1.366 0 .32']:
        a,b,y,lo=row(s)
        r=a/B*R('.084')/(R('1.45')-a)
        assert -R('.35')+R('.85')*r>=y
        assert (1+y)/(1+L*(1-y))*(R('1.345')+R('.655')*y)/(R('1.345')+R('.655')*L*(1-y))>lo>1-1/b
    print('05,15 ratio table passes')
    assert R('1.8')*R('.768')-R('1.4')*R('.91')*(M-R('.4'))-R('.4')*R('.405')*(R('1.4')*L+M)>0
    for s in ['-.4 .2 .14 .10','-.22 .4 .22 .21','-.04 1 .33 .27']:
        b,r,lo,hi=row(s)
        assert (1+b)/(1+L*(1-b))*(R('1.26')+R('.66')*b)/R('1.71')>lo>hi>1-1/R('1.45')-R('.084')/(R('1.45')*B*r)
    print('06,13 time partition passes')
    assert -R('.854')*R('1.96')+R('.48')*(R('1.48')+M)+R('1.48')*R('.447')*(M-R('.48'))<0
    assert -3-2*L+8-3*R('.447')*(2*L-1)>0
    assert 3*R(5,6)*(R(1,3)-R(13,113))*(L*R('1.324')+R('.324'))<R('.93')
    assert R('.48')/R('1.48')*(1-R('.93')*R('.172'))>1-1/B
    print('07,16 improved root and spread pass')
if __name__=='__main__': verify()
