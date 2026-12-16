"""Blind review replay for the sealed physics packet. No submitted code executes here."""
import sys, time, math, hashlib
from pathlib import Path
from itertools import combinations
from fractions import Fraction as Q
from functools import lru_cache
if not __debug__:
    raise RuntimeError("Use Python with assertions enabled.")
N=1<<256
def up(x,y):
    return -(-x//y)
class I:
    """Dyadic hulls. Arguments to this constructor are grid indices."""
    __slots__='l','r'
    def __init__(self,l,r):
        assert type(l) is int and type(r) is int and l<=r
        self.l,self.r=l,r
    def __add__(x,y):
        y=num(y)
        return I(x.l+y.l,x.r+y.r)
    __radd__=__add__
    def __neg__(x):
        return I(-x.r,-x.l)
    def __sub__(x,y):
        return x+(-num(y))
    def __rsub__(x,y):
        return (-x)+y
    def __mul__(x,y):
        y=num(y)
        c=x.l*y.l,x.l*y.r,x.r*y.l,x.r*y.r
        return I(min(c)//N,up(max(c),N))
    __rmul__=__mul__
    def __truediv__(x,y):
        y=num(y)
        assert y.l*y.r>0
        return x*I(N*N//y.r,up(N*N,y.l))
    def __rtruediv__(x,y):
        return num(y)/x
    def __gt__(x,y):
        return x.l>num(y).r
    def __lt__(x,y):
        return x.r<num(y).l
    def sign(x):
        return int(x.l>0)-int(x.r<0)
    def out(x,n=19):
        p=10**n
        def fmt(i):
            return ('-' if i<0 else '')+str(abs(i)//p)+'.'+str(abs(i)%p).zfill(n)
        return '['+fmt(x.l*p//N)+','+fmt(up(x.r*p,N))+']'
    def __repr__(x): return x.out()
def num(a):
    if isinstance(a,I): return a
    if type(a) is int: return I(a*N,a*N)
    assert isinstance(a,(str,Q)),a
    a=Q(a)
    return I(a.numerator*N//a.denominator,up(a.numerator*N,a.denominator))
def bounds(a,b):
    return I(num(a).l,num(b).r)
def extremum(fn,seq):
    return I(fn(a.l for a in seq),fn(a.r for a in seq))
def band(x,a,b):
    assert x>a and x<b, (x,a,b)
@lru_cache(maxsize=4096)
def single_exp(i):
    # Horner for exp(-u) on 0 <= u <= 1, through degree 60.
    # Lagrange remainder is between -1/61! and zero.
    assert 0<=i<=128*N
    u=I(i,i)/128
    s=num(1)
    for k in range(60,0,-1):
        s=1-u*s/k
    s=I(s.l-up(N,math.factorial(61)),s.r)
    assert s>0
    for _ in range(7):
        s=s*s
    return s
def expm(x):
    x=num(x)
    return bounds(single_exp(x.r),single_exp(x.l))
def unit_log(x):
    assert 1<=x<=2
    t=num((x-1)/(x+1))
    y=num(0)
    for j in reversed(range(1,171,2)):
        y=Q(1,j)+y*t*t
    # Omitted tail <= 2*(1/3)^171/(171*(1-1/9)).
    return 2*t*y+I(0,up(N*18,171*8*3**171))
def logq(x):
    x=Q(x)
    assert x>0
    if x<1: return -logq(1/x)
    k=0
    while x>2:
        k+=1
        x/=2
    return k*unit_log(Q(2))+unit_log(x)
def det(m):
    if len(m)==1: return m[0][0]
    return sum(v*(-1)**j*det([r[:j]+r[j+1:] for r in m[1:]]) for j,v in enumerate(m[0]))
idx=range(4)
def spectrum(q,edges,control=False):
    # H f = lambda diag(q) f. Use sums of principal minors for
    # coefficients of det(lambda I - diag(q)^(-1) H) / lambda.
    H=[[num(0) for j in idx] for i in idx]
    for (i,j),d in edges.items():
        edge=q[i]*q[j]*d
        H[i][j]=H[j][i]=-edge
        H[i][i]+=edge
        H[j][j]+=edge
    def e(k):
        return sum(det([[H[i][j] for j in S] for i in S])/math.prod(q[i] for i in S)
                   for S in combinations(idx,k))
    a,b,c=map(e,(1,2,3))
    def test(x):
        z=((x-a)*x+b)*x-c
        assert z.sign(), (x,z)
        return z.sign()
    grid=list(map(num,[0,3,10,100] if control else [0,2,'3.5',10]))
    # Perturbative samples have first root above 2 and second near 3.
    if not control and test(grid[1])<0:
        grid[1]=num('2.65')
    assert [test(x) for x in grid]==[-1,1,-1,1]
    roots=[]
    for k,(x,y) in enumerate(zip(grid,grid[1:])):
        left,right=x.l,y.r
        for _ in range(214):
            m=(left+right)//2
            if test(I(m,m))==(-1)**(k+1): left=m
            else: right=m
        roots.append(I(left,right))
    M=[[H[i][j]-(roots[0]*q[i] if i==j else 0) for j in idx] for i in idx]
    # column of the adjugate at the first positive root
    w=[(-1)**j*det([r[:j]+r[j+1:] for r in M[1:]]) for j in idx]
    f=[a/w[0] for a in w]
    for row in [q,*M]:
        res=sum(a*b for a,b in zip(row,f))
        assert not res.sign() and res.r-res.l<N//10**32
    return roots,f
def residuals(q,edges):
    out={}
    for i,j,k in combinations(idx,3):
        A,B,C=edges[i,j],edges[i,k],edges[j,k]
        a,b,d=q[i]*A,q[i]*B,q[j]*C
        m=extremum(max,[a,b,d])
        lo=q[j]*(C-B)/m
        hi=((q[i]-q[j])*(A-B)+(q[j]+q[k]/2)*(C-B))/m
        K=(b+d)/((q[i]+q[j])*A)
        assert (K-1).sign(),K
        label=100*(i+1)+10*(j+1)+k+1
        out[label]=K,lo,hi,(hi if K>1 else lo)
    return out
def weights(x,t):
    return [expm(v*t) for v in x]
def evaluate(label,q,hot,cold,ds,m0,g0,lim,control=False):
    assert all(q[i]>q[i+1] for i in range(3)) and q[-1]>0
    d=list(map(Q,ds.split()))
    assert len(d)==6 and min(d)>0
    edges=dict(zip(combinations(idx,2),d))
    R=residuals(q,edges)
    roots,f=spectrum(q,edges,control)
    def avg(w):
        return sum(v*a for v,a in zip(w,f))/sum(w)
    bh,bc=avg(hot),avg(cold)
    assert bh<0 and bc<0
    G=1-bh/bc
    m=extremum(min,[a[3] for a in R.values()])
    for key,(K,lo,hi,chosen) in R.items():
        assert lo>0 and hi>0 and ((K<1)==(key==234)), (label,key,K,lo,hi)
    unique=[k for k in R if all(k==j or R[k][3]<R[j][3] for j in R)]
    if label[:6]=='20-tie':
        assert not unique and all(not (R[k][3]-m0).sign() for k in (124,134,234))
        unique=['124=134=234']
    assert len(unique)==1 and (lim is None or unique==[lim]),(label,unique,lim)
    assert (m>m0 or label[:6]=='20-tie' and not (m-m0).sign()) and G>g0,(label,m,G,m0,g0)
    assert (Q(g0)>=Q('.01'))==(G>Q('.01')), (label,m,G)
    if label[:6]!='20-tie':
        assert (Q(m0)>=Q('.001'))==(m>Q('.001')), (label,m,G)
    assert m.r-m.l<N//10**30 and G.r-G.l<N//10**28,(label,m,G)
    print(label,'minimum at',unique[0],'m',m.out(43),'G',G.out(39))
    print('  roots',*roots,'f',*f,'b(h),b(c)',bh,bc)
    for key,(K,lo,hi,chosen) in R.items():
        print(' ',key,'K',K.out(25),'low',lo.out(26),'high',hi.out(26))
    return m,G,edges,avg
def point(label,x,d,h,c,m,g,lim=None):
    h,c=Q(h),Q(c)
    if x.startswith('q '):
        q=list(map(num,x[2:].split()))
        x=[-logq(v) if Q(v)<1 else num(0) for v in x[2:].split()]
        band(x[-1],'5.99990002592908','5.99990002592909')
    else:
        x=list(map(Q,x.split()))
        q=weights(x,1)
    assert 0<h<c<1 and len(x)==4 and not num(x[0]).sign()
    assert all(x[i]<x[i+1] for i in range(3))
    m,G,edges,avg=evaluate(label,q,weights(x,h),weights(x,c),d,m,g,lim)
    if str(label) in ('08','17'):
        assert avg(weights(x,Q('.1')))<avg(weights(x,Q('.2')))<0
        edges[2,3]=Q('1.001')
        assert any(v[3]<0 for v in residuals(q,edges).values())
    if str(label) in ('09-limit','06-limit'):
        band(m,'4.9999e-21','5.0000e-21')
        band(G,'1.54919023410011e-11','1.54919023410012e-11')
    return m,G
def control():
    q,h,c=([num(Q(t)**k) for k in [0,1,13,150]] for t in ('19/21','499/500','179/180'))
    m,G,_,_=evaluate('control',q,h,c,'.01646 2.504 2.648 29.12 2.928 3.044',
                     '.00102316810763947','.01209002022505677',124,True)
    assert m<'.00102316810763948' and G<'.01209002022505678'
    e=logq('21/19')
    print('control span,h,c',150*e,logq('500/499')/e,logq('180/179')/e)

# x2 x3 x4 / d12 d13 d14 d23 d24 d34 / h c m_floor G_floor limiting_triple
# q-prefixed rows specify bath weights instead of energies.
table="""
01 .0000001 .222 6 .000001 1 1.01 2.22 1.011012 1.013789 .000001 .054 .00100186585097 .00960802651367 234
02 .0000062 .225 6 .000001 .99002 1 2.203 1.001007 1.003768 .000001 .0539 .00100077936867 .00960140464476 234
03 q.9999999 .7988 .002479 .000001 .9901 1 2.2 1.001 1.003756 .00001 .054 .00100013936085 .00961031878834 124
04 .0000001 .224 6 .000001 .99 1 2.2 1.00101 1.0038 .0000001 .054 .001010131537216 .009576964757897 124
05 .00000226 .224855 6 .000001 .990028 1 2.2012 1.0010031 1.0037624 .000001 .0539174 .00100107903828 .00960825167130 124
05-A 1e-10 .22456952786237525 6 1e-10 .9900390416962929 1 2.2002253108532592 1.0009997607911825 1.0037539670916866 1e-10 .05393773453961308 .001000000009 .00961653 0
05-B 1e-10 .22524050847090557 6.04 1e-10 .9900679184510406 1 2.2004158651153727 1.000999809366922 1.0037561029994109 1e-10 .05478372386949345 .001000000009 .01001013 0
05-C 1e-24 1e-12 14.095842188965198 .1 1 1 2 1.000000000000000000000002 1.000000000000000000000004 .06300190 .09674614599 9e-25 .010000002 0
06 .0000001 .22462 6 .0000008 1 1.010058 2.22216 1.011068 1.01385 .000001 .053937 .0010000705001605 .0096157156831427 234
06-limit 1e-20 1e-10 11.211737 .5 1 1 2 1.00000000000000000001 1.00000000000000000002 .09899 .09899157 4.9999e-21 1.54919023410011e-11 234
06-gain 1e-20 1e-10 14.09584 .5 1 1 2 1.00000000000000000001 1.00000000000000000002 .0630019 .096746147 4.9999e-21 .01000000215863 234
06-A 1e-10 .224613165011 6 1e-10 1 1.010057955041 2.222099434225 1.011067771401 1.013849480813 1e-10 .053937604373 .00100000002951 .00961653059915 124
06-B 1e-10 .272021827031 15.505130525625 1e-10 1 1.008344331286 2.226685978009 1.009353685009 1.012276467962 .05729686618 .08903603210 .00100000002996 .01000000100095 234
06-C 1e-10 .225263986518 6.038974957564 1e-10 1 1.010029121991 2.222169480937 1.011038957355 1.013822565497 1e-10 .054762140441 .00100000002975 .01000000100022 124
06-D 1e-10 .212871025552 6 1e-10 1 1.009416577689 2.218484618709 1.010314370070 1.012756464153 1e-10 .054949487891 .00088972799862 .01000000100010 124
07 .00000226 .224855 6 .000001 .990028 1 2.2012 1.0010031 1.0037624 .000001 .0539174 .00100107903828 .00960825167130 124
08 .0000003 .224632 6 .000001 .990041 1 2.20014 1.00100016 1.0037546 1e-9 .053936 .00100006146234125 .00961568092821858 234
08-near 1e-20 1e-10 11.211737 .5 1 1 2 1.00000000000000000001 1.00000000000000000002 .09899157 .098991578 4.99e-21 3.95659e-16 234
08-short 1e-20 1e-10 4.00001 .5 1 1 2 1.00000000000000000001 1.00000000000000000002 1e-8 4e-7 4.99e-21 6.54642e-13 234
09 .0000001 .22462 6 .0000008 1 1.010058 2.22216 1.011068 1.01385 .000001 .053937 .0010000705001605 .0096157156831427 234
09-limit 1e-20 1e-10 11.211737 .5 1 1 2 1.00000000000000000001 1.00000000000000000002 .09899 .09899157 4.9999e-21 1.54919023410011e-11 234
12 .000006 .225093 6 .00000004 1 1.0100884 2.22549 1.0111056 1.0138958 .000001 .053898 .00100104971232 .00960096481322 234
13 .0000001 .2252 6 .000001 .990065 1 2.2002 1.0010002 1.003757 .0000001 .05 .001000322473451 .009566352711782 234
16 .000001 .225 6 .000001 1 1.01 2.225 1.011012 1.0138 .0000001 .054 .00100056873895077 .00961115738274868 234
17 .0000003 .224632 6 .000001 .990041 1 2.20014 1.00100016 1.0037546 1e-9 .053936 .00100006146234125 .00961568092821858 234
18 .000006 .225093 6 .00000004 1 1.0100884 2.22549 1.0111056 1.0138958 .000001 .053898 .00100104971232 .00960096481322 234
19 .0000001 .224 6 .000001 .99 1 2.2 1.00101 1.0038 .0000001 .054 .001010131537216 .009576964757897 124
10-A 1e-11 .22461320877 6 1e-10 1 1.010057953430 2.222099609375 1.011067769678 1.013849479375 1e-10 .053937605 .00100000000991 .00961653083384 234
10-B 1e-11 .22526409149 6.03898 1e-10 1 1.010029108437 2.222169799805 1.011038943686 1.013822552464 1e-10 .054762137 .00100000001012 .01000005104092 234
10-C 1e-11 .27202188492 15.50513458252 1e-10 1 1.008344326075 2.226685256958 1.009353679682 1.012276461799 .05729682 .089036028 .00100000000975 .01000003196324 134
10-D 1e-11 .21287128448 6 1e-10 1 1.009416596916 2.218484802246 1.010314392088 1.012756494790 1e-10 .054949462 .00088968634852 .01000015031112 234
10-E 1e-36 1e-18 peak .5 1 1 2 1.000000000000000000000000000000000002 1.000000000000000000000000000000000003 .09899157811385 .098991578113851 4.999999999999e-37 1.99616368e-29 234
10-F 1e-36 1e-18 6 .5 1 1 2 1.000000000000000000000000000000000002 1.000000000000000000000000000000000003 .07042223501749 .070422235017495 4.999999999999e-37 1.92478461e-28 234
11 1e-6 .225 6 1e-6 1 1.01 2.225 1.011012 1.0138 1e-7 .054 .00100056873895077 .00961115738274868 234
11-A 1e-7 .272 15.5 1e-6 1 1.0083 2.226 1.009310 1.012234 .05728 .089 .00100058382835 .01000974094146 0
11-B 1e-8 .22528 6.0391 1e-6 1 1.0100283 2.22217 1.0110382 1.013822 1e-8 .05478 .00100005271625 .01000102450477 0
11-C 1e-10 .22461319 6 1e-10 1 1.01005795 2.2220992 1.011067767 1.01384948 1e-10 .0539376 .00100000066764 .00961652742182 0
11-D 1e-20 1e-10 11.212 .5 1 1 2 1.00000000000000000002 1.00000000000000000003 .09899 .0989915 4.9999999994e-21 1.545224e-11 0
11-E 1e-10 .22818271 6 1e-10 1 1.01025578 2.2232051 1.01130119 1.01419201 1e-10 .0536264 .00103500638478 .00950022261813 0
14-A 1e-12 .22461318 6 1e-10 .990042202 1 2.1999721 1.00099976071 1.00375377033 1e-10 .0539376 .001000000027780 .009616530780479 0
14-B 1e-12 .21938645 6 1e-10 .990323851 1 2.1990003 1.00094972520 1.00355124560 1e-10 .0543902 .000950000026737 .009787049850509 0
14-limit 1e-26 1e-13 peak 3/7 1 1 3/2 1.00000000000000000000000001 1.00000000000000000000000002 .098991578 .09899157811 4.28578e-27 8.03510e-20 124
15-A .0000062 .225 6 .000001 .99002 1 2.203 1.001007 1.003768 .000001 .0539 .00100077936867 .00960140464476 234
15-B 1e-10 .225 6 1e-8 .990058855934 1 2.2 1.000999760981 1.003754871508 1e-9 .0539 .00100000019967 .00961651543464 0
15-C 1e-10 .225 6 1e-8 .989859952163 1 2.2 1.001019776586 1.003829989311 1e-9 .0539 .00102000019951 .00954953853827 0
15-D 1e-10 .221 6 1e-8 .990388404834 1 2.2 1.000949725472 1.003556631991 1e-9 .0541 .00095000019965 .00978661390527 0
15-E 1e-10 .234 15 1e-8 .990451628435 1 2.2 1.001001001148 1.003781019587 .057 .088 .00100000019975 .01010334396138 0
15-F 1e-22 1e-11 14.09584 .5 1 1 2 1.0000000000000000000002 1.0000000000000000000003 .0630019 .09674615 4.99999999e-23 .01000000221842 234
15-G 1e-22 1e-11 11.211737 .5 1 1 2 1.0000000000000000000002 1.0000000000000000000003 .09899 .0989915781 4.99999999e-23 1.549455e-11 234
20 q.9999999 .7988 .002479 .000001 .9901 1 2.2 1.001 1.003756 .00001 .054 .00100013936085 .00961031878834 124

"""
def examples():
    control()
    for row in table.strip().splitlines():
        if not row.strip(): continue
        t=row.split()
        assert len(t)==15,row
        if t[3]=='peak':
            h=Q(t[10])
            t[3]=str(1/(h*(1-h)))
        if t[0]=='10-D':
            for i in (6,8,9):
                t[i]=str(1+Q('.99995')*(Q(t[i])-1))
        x=' '.join(t[1:4])
        x='q 1 '+x[1:] if x.startswith('q') else '0 '+x
        point(t[0],x,' '.join(t[4:10]),*t[10:14],int(t[14]) or None)
    extra20()
def extra20():
    # The exactly active constraints of the auxiliary code in paper 20.
    rows="""
A .79882517 .002478752177 2.20001 .001 1e-9 .0539373 6 .00961653055581
B .80824 .002478752177 2.19783 .0008897 1e-9 .054947 6 .01000010169928
C .79830506 .002383941664 2.20014 .001 1e-9 .0547623 6.039 .01000024848492
D .76183768 .00000018459 2.20830 .001 .0572968 .0890359 15.506 .01000004
E .598592 .0000000245685 2.25018 .004 .05 .08048 17.522 .01084600250102
"""
    def work(code,qs,ds,h,c,cap,m,g,lim):
        x=[-logq(e) if e<1 else num(0) for e in qs]
        assert x[3]<cap and 0<h<c<1
        print('20',code,'x4',x[-1])
        evaluate('20-'+code,list(map(num,qs)),weights(x,h),weights(x,c),
                 ' '.join(map(str,ds)),m,g,lim)
    for line in rows.strip().splitlines():
        code,*vls=line.split()
        v,w,d,m,h,c,cap,g=map(Q,vls)
        u=1-Q('1e-12')
        a=Q('1e-10')
        e=(1+w/2-(1-u)*a)/(u+w/2-m*u)
        k=e+m*u*d/v
        b=(1+w/2+m-(v+w/2)*k)/(1-v)
        qs=[Q(1),u,v,w]
        ds=[a,b,Q(1),d,e,k]
        # Rational cross-multiplication at the selected normalized residuals.
        assert (1-u)*(a-1)+(u+w/2)*(e-1)==m*max(a,1,u*e)
        assert (1-v)*(b-1)+(v+w/2)*(k-1)==m*max(b,1,v*k)
        assert v*(k-e)==m*max(u*d,u*e,v*k)
        work('tie'+code,qs,ds,h,c,cap,m,g,None)
    r=Q('1e-14')
    work('edge',[1,1-r*r,1-r,Q('.0000135146401688')],
         [Q(1,2),1,1,2,1+2*r*r,1+3*r*r],Q('.0989915781'),Q('.098991578113'),
         Q('11.212'),Q('4.999999999e-29'),Q('1.1854197534350759474e-21'),234)


def solve_sign(l,r,fun):
    l,r=Q(l),Q(r)
    direction=fun(l).sign()
    assert direction and fun(r).sign()==-direction
    for _ in range(85):
        m=(l+r)/2
        s=fun(m).sign()
        assert s
        if s==direction:
            l=m
        else:
            r=m
    return bounds(l,r)
def scalars():
    E=expm
    t=solve_sign('.09899157811385210658','.09899157811385210659',
                 lambda t:E(1/(1-t))-3*t/(1-t))
    rho=t/(1-t)
    band(rho,'.10986753920304','.10986753920305')
    cs=solve_sign('.070422235017498467','.070422235017498470',lambda s:(5-6*s)*E(6*s)-3)
    gain=1-(3+E(6*cs))/(4*(1-cs))
    band(gain,'.01692346','.01692347')
    print('Strict cutoff, span six cutoff, limiting gain',t.out(26),cs.out(26),gain)
    assert 9*E(Q(10,9))<3 and 10*E(Q(11,10))>3
    # Paper 01, including the two grids.
    assert -3*E('.1')+20*E('1.4')<4 and 30*E('1.65')<Q('6.5')
    assert 1-(2/E('.1')+E('.9'))/3<Q(2,13)
    assert Q('.25')/(1-E('2.25'))>Q('.279') and E('1.279')<Q('.279')
    assert 9**9<10**10*Q('.697')**9
    assert E('.25')/4>Q('.697')*Q('.279') and 10*E('2.25')>1
    assert Q('.697')+E(1)<1+E('2.5') and E('.25')+E(1)>1
    for t,goal in [(Q('.1'),Q('-.045')),(Q('.13'),0)]:
        vals=[]
        for i in range(250):
            v=t/(1-t)+Q(i,2000)
            vals.append(v*(1+2*E(Q(i+1,1000)/t))-E(1+v))
        x=extremum(min,vals)
        assert x>goal
        print('01 lower hull',t,x)
    # Papers 03 and 20.
    assert E(Q(4,3))<Q(1,3) and E('1.28')<Q('.279') and E('.28')>Q('.75')
    band(E(Q(7,6)),'.31',Q(5,16))
    band(E(Q(10,9)),'.329','.3299')
    assert logq(Q(383,266))<Q('.365')
    gain=(Q('.383')*logq(Q(383,266))-Q('.117'))/Q('2.32')
    assert gain<Q('.00983')
    print('03 integrated log bound',gain)
    a=Q('.109')
    assert 2*a-3*a*a/4>Q('.209')
    assert Q('.26')/(1-E(Q('.26')/a))>Q('.28')
    assert Q('.321')*E('.43')<Q('.209') and E('1.19')<Q(1,3)
    assert Q('.26')*(1+a)/a<3 and E(2)>Q('.135')
    assert (1+5*a)/(16*(1+Q(1,9))**2)>Q('.07')
    assert Q('.085')**2<4*Q('.07')*Q('.0592')
    # Papers 04, 05, 06, 08, 09, 11, 12, 13, 14, 15.
    assert Q('.098')*Q('3.76')>E(1) and 2*E('.4')>1
    assert E(5)<Q('.007') and 5*E(1)/2<1 and 9*E(1)/4+4*E('1.5')<2
    assert E('.69')<Q('.502') and E('.5')>Q('.5') and E('1.5')<Q('.25')
    assert 2*Q('1.101111')*Q('.999')+Q(10,9)>Q('3.31')
    assert 10*E(Q(10,9))<Q('3.30') and 3*E('1.61')<Q('.61')
    assert 100*E('4.9')<1 and 3*E(Q(5,3))<Q(2,3)
    assert 2/(3*(2*(1-Q('.098'))+1))>Q('.237')
    assert Q('2.98')*Q('.99')/Q('2.2')>Q(11,9)
    # Paper 10, two interval ranges and curvature bounds.
    assert -Q('2.1')*E('.1')+6*E(2*a)<3
    assert -2*E(Q(2,9))+6*E(3*a)<4 and 9*E(5*a)<6
    assert (1-E('.9'))/Q('2.7')<Q(1,4)
    assert Q('1.8')/(1-E('1.8'))<Q('2.16')
    assert 3*E(a*Q('1.6'))<Q('2.6')
    values=[]
    for i in range(260):
        l,r=Q(i,100),Q(i+1,100)
        s=l/(1-E(l)) if i else num(1)
        values.append(3*E(a*(s-1))-s*(1+2*E(10*r/9)))
    n,m=extremum(max,values[:180]),extremum(max,values[180:])
    assert n<Q('.223') and m<Q('-.088')
    print('10 upper hulls',n,m)
    center,C=Q('.42'),Q('1.025')
    assert Q('1.423')**2<1+C<Q('1.4231')**2
    assert center**2+6*Q('2.4231')*E(center+Q('2.423'))<C
    T,h=Q('.09899157811386'),Q('.08585')
    assert (T-h)**2/(2*(1-T)**2)+C*(logq(T/h)-(T-h)/T)<Q('.01005')
    for z,T,h in [(6,Q('.070423'),Q('.026')),(Q('5.16'),Q('.05076'),Q(0))]:
        assert z*T*(1-T)<1 and ((1-T)*z-1)*E(z*T)<3
        assert (T-h)**2/2*(1/(1-T)**2+Q(z)**2/4)<Q('.01005')
    assert -logq('.99')>Q('.01005')
    # 05 and 15 optimize the reduced gain by the critical point in cold t.
    def H(p): return 1+p+3/E(p)
    def psi(p): return p/(1+3/E(p))
    for h in map(Q,['.06300190','.063001903','.063001904','.06300191']):
        p=solve_sign('1.3','1.4',lambda v:psi(v)-psi(h*H(v)))
        z=H(p)
        c=p/z
        assert h*z<1 and 1+rho<p and c>h
        G=1-(1-h)*(3+E(p))/((1-c)*(3+E(h*z)))
        assert (G>Q('.01'))==(h<=Q('.063001903')) and (G-Q('.01')).sign()
        print('05/15 h, limiting optimal G',h,G)
    p=solve_sign('.01','1',lambda v:(1+v)*E(v)-Q('.96'))
    band(H(p),'5.4184868939','5.4184868940')
    print('15 limiting span',H(p))
    # Paper 06, the log-based tangent check.
    h=Q('.063001904')
    B=1-h
    for v in [Q('.3'),Q('.3722436557')]:
        y=Q('.01')+(h-Q('.01'))*v
        l=logq(3*y/(B*v))
        f=B*v*l-logq(Q('.99')*(1-v))
        g=B*(l-Q('.01')/y)+1/(1-v)
        curvature=1/(1-v)**2-B*Q('.0001')/(v*y*y)
        if v==Q('.3'):
            assert curvature>Q('1.57') and g<Q('-.13')
        else:
            assert f>Q('2e-9')
            band(g,'-1e-10','1e-10')
        print('06 tangent',v,f,g)
    # 09: distinguish the actual fourth energy from the unrounded analytic optimum.
    h=Q('.09899')
    assert abs(1/(h*(1-h))-Q('11.211737'))>Q('.0000005')
    print('09 unrounded analytic choice',num(1/(h*(1-h))))


def thermal06(W,p,q,cap):
    # Bernstein subdivision over r in [0,1], no minimizer search or coefficient rounding.
    def factor(a):
        v=(1-a)/(1+a)
        return 2*(1+v**2/3+v**4/5)/(W*(1+a))
    def positive(p,q):
        D=1-p
        b=min(Q('.03'),cap/D)
        y=D*factor(p)
        assert 0<y<1
        a=(Q('3.9612')-D*(1+b))*factor(q)
        coeff=[Q('.0388')*(1+Q('.993')*b)]
        for i in range(1,10):
            coeff.append(a/i)
            a*=1-y/i
        coeff[1]+=Q('2.9612')*b-1
        # Degree 9 Bernstein coefficients on [0,1].
        scale=math.lcm(*(x.denominator for x in coeff))
        c=[int(x*scale) for x in coeff]
        h=[sum(c[i]*math.comb(j,i)*(252//math.comb(9,i)) for i in range(j+1)) for j in range(10)]
        stack=[(h,0)]
        while stack:
            h,n=stack.pop()
            if min(h)>0: continue
            if min(h[0],h[-1])<=0 or n==16: return False
            l,r=[],[]
            for j in reversed(range(10)):
                l.append(h[0]<<j)
                r.append(h[-1]<<j)
                h=[a+b for a,b in zip(h,h[1:])]
            stack.extend(((l,n+1),(r[::-1],n+1)))
        return True
    todo=[(p,q)]
    count=0
    while todo:
        p,q=todo.pop()
        if positive(p,q):
            count+=1
        else:
            assert q-p>Q(1,2**32)
            mid=(p+q)/2
            todo.extend(((p,mid),(mid,q)))
    return count
def rate06(p,q,cap):
    # Direct cross-products for (16). All unit-scaled integers denote multiples of 1/B
    # except D,K at B^2 and L,U at B^4. Keep composite products exact.
    B=10**15
    def idx(x):
        n=B*x
        assert n.denominator==1
        return int(n)
    cap=idx(cap)
    ell=idx(Q('.007'))
    m=B//1000
    B2=B*B
    todo=[(idx(p),idx(q),0,idx(Q('.625')),0,idx(Q('.029')))]
    seen=accepted=low=0
    while todo:
        seen+=1
        assert seen<1_500_000
        p,q,x,y,a,b=todo.pop()
        # x,y enclose xi. a,b enclose alpha.
        y=min(y,up(B2,B+p))
        beta=min(cap,up(3*(B-p),100))
        b=min(b,up(15*beta*y,B))
        if y<x or b<a: continue
        z,Z=B-b,B-a
        h=min(up(165*y,10000),up(b*B,2*(B+p))+up(beta*y,B))
        et=max(x,B-up(q*y+ell*h,B))
        ET=B-p*x//B
        e,E=max(0,et-y),ET-x
        if E<0: continue
        i=B+et*B//Z
        Imax=B+up(ET*B,z)
        g=up(q*(z+y),z)
        D=B2-q*Z
        Dmax=B2-p*z
        K=z*p
        Kmax=Z*(q+ell//2)
        M=(B2-q*y)*(Z+x)//(B*Z)
        Mmax=up((B2-p*x)*(z+y),B*z)
        L=max(0,(B2-(B+q+ell)*h)*D-h*g*Kmax)
        dx=max(0,x-h)
        U=max(0,p*dx*D-h*g*Kmax)
        assert et>=h and M>0 and D>=0
        use_low=x*U>h*(Mmax*Kmax+E*Dmax)*B
        if use_low:
            g0,g1=p,q
        else:
            g0=2*p*B//(B+p)
            g1=up(2*q*B,B+q)+ell//2
        # Lower and upper sides at scale B^7, cleared by the upper numerator of A_*.
        den=Z*(B+ell//2)
        left=(L*e*g0+B*(et-h)*m*M*K)*(a+m)*B2
        left+=den*(U*m*(e*B+x*i)+p*dx*m*m*M*B2)
        right=den*h*Imax*(E*Dmax*g1+m*Mmax*Kmax)*B
        if left>right:
            accepted+=1
            low+=int(use_low)
        else:
            widths=(q-p,y-x,32*(b-a))
            assert max(widths)>32
            j=2*widths.index(max(widths))
            t=[p,q,x,y,a,b]
            h=(t[j]+t[j+1])//2
            assert t[j]<h<t[j+1]
            todo.append(t[:j]+[h]+t[j+1:])
            todo.append(t[:j+1]+[h]+t[j+2:])
    return seen,accepted,low
def span06():
    # Distinguish the written arithmetic error from the inequality actually needed.
    t=Q('.6')
    assert Q('.52')*t<Q('.162')*Q('3.2')*(t+Q('.0035'))<Q('.522')*t
    assert Q('.522')<1-Q('.0165')
    for W,p,q,c in [(5,0,1,0),(6,0,'.6',0),(6,'.6','.73','.0025'),
                    (6,'.73','.77','.00291'),(6,'.77',1,'.00302')]:
        p,q,c=map(Q,(p,q,c))
        n=thermal06(W,p,q,c)
        rates=rate06(p,q,c) if c else ()
        print('06 thermal',W,p,q,n,'rate visits, accepted, forced low',rates,flush=True)


@lru_cache(None)
def interp(m,l,h,d):
    # Matrix from values at 0,...,m to m! d^m (1+t)^m times
    # the interpolation polynomial at (l+h*t)/(d*(1+t)).
    # Lagrange denominators are (-1)^(m-i) i! (m-i)!.
    columns=[]
    for i in range(m+1):
        z=[(-1)**(m-i)*math.comb(m,i)]
        for j in range(m+1):
            if j==i: continue
            s,t=l-d*j,h-d*j
            z=[a*s+b*t for a,b in zip(z+[0],[0]+z)]
        columns.append(z)
    return tuple(zip(*columns))
def polynomial_test(value,deg,region):
    # Direct evaluations on a formal interpolation lattice, then transform each axis.
    # No division by quantities that could vanish at an interpolation node.
    from itertools import product
    grid=[range(n+1) for n in deg]
    t={i:value(*i) for i in product(*grid)}
    for axis in range(3):
        mat=interp(deg[axis],*region[axis])
        for other in product(*[range(1) if k==axis else v for k,v in enumerate(grid)]):
            keys=[other[:axis]+(j,)+other[axis+1:] for j in grid[axis]]
            row=[t[k] for k in keys]
            for key,weights in zip(keys,mat):
                t[key]=sum(r*w for r,w in zip(row,weights))
    assert min(t.values())>=0
    # a interior, b and g may be endpoints in the rate calculation.
    for j in (0,deg[1]):
        for k in (0,deg[2]):
            assert t[0,j,k]>0
    return sum(v>0 for v in t.values())
def polynomials11():
    # Direct scalar formula. S denotes g times the denominator sum.
    # Cleared H and D have degree <= k+1 in a, 2 in b and 2 in g.
    # This uses cancellation of the common term -9 K (1-w) times the thermal moment.
    for k in [None,*range(10,16)]:
        n=k or 10
        count=0
        positives=0
        for second in ([0] if not k else [0,1]):
            gbox=(981,1000,9000) if not k else ((10,11,100) if k==10 else (k-1,k,k*(k-1)))
            bbox=(0,1,1) if not k else (second,second+1,2)
            region=((1,2,2),bbox,gbox)
            for wmax in [False,True]:
                for ymax in [False,True]:
                    def value(a,b,g):
                        S=g*sum(a**i for i in range(n))+(1-(n-1)*g)*a**(n-1)
                        w=b if wmax else 0
                        y=((502-310*b) if second else (279+280*b)) if ymax else 0
                        F=216 if k and not second else 200
                        R=900*(S-g)+300*(b-w)*S
                        shift=(11-100*g) if k else 0
                        Z=1+a+b
                        moment=2000*a*(1-a)+y*(1+a)
                        raw=1800000*a*g+300*y*(1+a)*S+10*shift*(1+a)*R
                        H=raw*Z-R*moment
                        if part==1: return H
                        C=1000*(1+a)*(R-F*(1-w)*Z*S)
                        D=raw-F*(1-w)*S*moment
                        theta=11 if k else 100*g
                        return H*((100-theta)*C+100*D)-3*theta*C*C
                    for part in [1,2]:
                        degrees=(part*(n+1),part*2,part*2)
                        positives+=polynomial_test(value,degrees,region)
                        count+=1
        print('11',k or 'threshold','forms passed',count,'positive coefficients incl. degree elevation',positives,flush=True)
    h=Q('.06374')
    t=Q(11,111)
    assert (h/t)**11*((1-h)/(1-t))**100>Q('.99')**100


@lru_cache(maxsize=100000)
def fast_exp(x):
    # For box tests use a positive Taylor series on x/128 and inversion.
    assert 0<=x<=128*N
    H=N*128
    term=l=r=N
    L=R=N
    for j in range(1,22):
        l=l*x//(j*H)
        r=up(r*x,j*H)
        L+=l
        R+=r
    R+=up(2*r*x,22*H)
    a,b=N*N//R,up(N*N,L)
    for _ in range(7):
        a,b=a*a//N,up(b*b,N)
    return I(a,b)
def decay(x):
    x=num(x)
    return bounds(fast_exp(x.r),fast_exp(x.l))
def phi(x):
    # Monotone integral (1-exp(-x))/x, continued to zero.
    x=num(x)
    def one(n):
        return (1-fast_exp(n))/I(n,n) if n else num(1)
    return bounds(one(x.r),one(x.l))
def boxes04():
    def vals(x):
        t=bounds('.098','.10')
        q=decay(x)
        w=decay(t*x)
        return q,w,(1-t)*w*phi((1-t)*x)
    todo=[(num(0),num(1),num(0),num(4))]
    n=0
    u=v=N*100
    while todo:
        a,b,y,z=todo.pop()
        A=bounds(a,b)
        Y=bounds(y,z)
        s,t,ds=vals(Y)
        r,R,dr=vals(A*Y)
        dr=A*dr
        P=1+r
        H=s*phi(Y)/(Q(3,2)*P*s+r*(1-s))
        D=P+s+Y*H
        m=D*(t+A*R)-Q('3.76')*(ds+dr-H)
        k=t*D*(1+R*(1-A))-Q('3.76')*(P*ds-s*dr-(1+R)*H)
        if m>0 and k>0:
            u,v=min(u,m.l),min(v,k.l)
            n+=1
        else:
            assert b-a>Q(1,16384) and n<250000
            h=(a+b)/2
            j=(y+z)/2
            todo.extend([(a,h,y,j),(a,h,j,z),(h,b,y,j),(h,b,j,z)])
    print('04 accepted squares, positive lower bounds',n,I(u,u),I(v,v),flush=True)
def peak(a,l,r,k,lo,hi):
    # Maximum of (a*x-k) exp(-t*x) over [l,r] x [lo,hi].
    # r=None means the third energy has no upper bound.
    if r is not None and a*r<k:
        return (a*r-k)*decay(hi*r)
    top=k/a+1/lo
    if r is not None:
        top=extremum(min,[top,r])
    x=extremum(max,[l,top])
    return (a*x-k)*decay(lo*x)
def two_dimensional(index,first,last,extra=0):
    # Cartesian subdivision with shared faces, restricted to y <= r.
    a,b=num(first),num(last)
    def D(x):
        return 1/((1-a)*phi((1-a)*x))
    def difference(x):
        return decay(b*x)-decay(x)
    leaves=0
    todo=[(num(0),num(50),num('.01' if index=='D' and Q(first)<Q('.1') else 0),num(50))]
    while todo:
        y,Y,r,R=todo.pop()
        if y>R: continue
        r=extremum(max,[y,r])
        Y=extremum(min,[Y,R])
        z,u,u0=decay(y),decay(r),decay(R)
        e=extremum(min,[difference(r),difference(R)])
        e=extremum(max,[e,num(0)])
        # phi_y(b) = (1-b) exp(-b y) phi((1-b)y)/phi(y).
        f=(1-b)*decay(b*y)*phi((1-b)*y)/phi(y)
        if index=='D':
            den=(1-decay(Y))*f
            t=1+z
            g=(1-z)/(6*(1-u0)) if u0<1 else num(0)
            h=u0/(2*t*(z+(2+(t+u)/2)*u0))
            rho=extremum(min,[g,h])
        else:
            den=(2+u)*f
            rho=num('.237' if index=='R' else 0)
        frac=e/(e+den) if e+den>0 else num(0)
        weight=I(frac.l,frac.l)
        k=(1-weight)*D(y)+weight*D(r)+extra
        k=I(k.l,k.l)
        alpha=I(N-rho.l,N-rho.l)
        j=b if index!='13' else a
        lhs=peak(1,y,Y,k,a,j)+peak(1,r,R,k,a,j)+peak(alpha,r,None,k,a,j)
        if lhs<k:
            leaves+=1
            continue
        assert leaves<250000 and (Y-y)+(R-r)>Q('1e-14'),(index,y,Y,r,R,k,lhs)
        if Y-y>R-r:
            middle=(Y+y)/2
            todo.extend(((y,middle,r,R),(middle,Y,r,R)))
        else:
            middle=(r+R)/2
            todo.extend(((y,Y,r,middle),(y,Y,middle,R)))
    return leaves
def boxes13_14():
    ends=['.10','.11','.12','.13','.14','.16','.20','.40']
    limits=list(map(Q,['.32','.16','.06',0,0,0,0]))
    assert sum((Q(y)-Q(x))*k for (x,y),k in zip(zip(ends,ends[1:]),limits))==Q('.0054')
    print('13 leaves',[two_dimensional('13',x,y,k)
                       for (x,y),k in zip(zip(ends,ends[1:]),limits)],flush=True)
    ends=['.098991578113852',*ends[:-1],'.25','.30','.40']
    for index in ['R','D']:
        print('14',index,'leaves',[two_dimensional(index,x,y)
              for x,y in zip(ends,ends[1:])],flush=True)


PINNED={
  "paper-01/evidence/constants.py": "f3f5e90a3946520dccbedd6493ab497a048c62989b330beddfcdd038b6b8c180",
  "paper-01/evidence/verify.py": "66d8fbfb6a85baa3bf9af3c6e49c1a6b4472c274501d8df95319cc5f15a5d582",
  "paper-01/paper.txt": "c27e119dbf92d753923b90dbd8bf481e224898538607f9fd254feffea483a764",
  "paper-01/report.md": "59e81caf682a7729c165554d726840e12bdbbfef57194ca3826e9f87c1478832",
  "paper-02/evidence/hot-proof.md": "ffce2accbd35b80ceca7d915743ad86505183e914ad853acbf703999a5d6b2f6",
  "paper-02/evidence/search.cpp": "c9a1bc22a4050fba9b8e8f500ba0dadc5287d2d17625b43632b5b11ce030a4f1",
  "paper-02/evidence/verify.py": "8bd22388259bd05f2d40d1492169d567c5e6e11e29d8e2873a80a20257f70222",
  "paper-02/paper.txt": "c7bd7da0e05e2cc374a28fdbf2d3c42d507d49209ae889f2bcfbc99cf74e59c5",
  "paper-02/report.md": "c0752f00160a87dcdc6f18bee98b5b5dd5da425cb71d7104ee6903b5821f61cb",
  "paper-03/evidence/certify.py": "af6d18fa4b810423748becf21013b438501f56e06295f4f4f0119f419e1e30d6",
  "paper-03/paper.txt": "c2795ff256af9bd000163937a4469e75a71d0ef81f647235929bc1ea23833dcb",
  "paper-03/report.md": "ede21496cda8eca4c0a6d92778eeda256762cd61e3660a31d8907f22d590a9ff",
  "paper-04/evidence/certify.py": "69684530fd96e47212489fcc1aa4b0c77b5598fdf98a6ac089292b4a00a3e259",
  "paper-04/evidence/hot.py": "dff6fd332c3fc8848167163e6e6fe97ce2cfda3312ec81afaadc62b345df9f59",
  "paper-04/evidence/search.cpp": "5906c61cc9b257cda4eac2c43d7b238cc639086726df91657200287aae4aaa41",
  "paper-04/paper.txt": "56e1ca42482612cd04888c5731c14844c90e1af880d03e035a7e0b7a6d0765f9",
  "paper-04/report.md": "b2a04ef46b8f5a3fc499353d621592857b7bad2d5df51b1b582c678ef17de57c",
  "paper-05/evidence/check.py": "a8c10464c46dbd3eec7655166a1ae01f52b6d60c2a520adc7a35fcec4e04ac08",
  "paper-05/paper.txt": "65d6aa8644b4fc72c1b9e4f55a7ed39169e40979cf9bd7297a32479a4e4c1526",
  "paper-05/report.md": "17723a5d3deaa4a45e406720e745665af52bab642c5cbf11f8acddf04b4c5cd3",
  "paper-06/evidence/span.py": "01e1310168a9682ec0785071ef72990328c3d3fbfa63c37b0df5758a4c5764ee",
  "paper-06/evidence/verify.py": "761c7c27527d1b4049e9ecf6a404a49809f8e2e26ea66603c638a21899d04f2f",
  "paper-06/paper.txt": "36de8c0e4a36ff353b8fb98fec6e2f06c2d74e2f3322c9d0aefc49d9b56431ff",
  "paper-06/report.md": "35299ae601710751fd9d5bbf624b72fc4d2092d3b18b6866e800fa6fdc5d407f",
  "paper-07/evidence/check.py": "48d2cc8693927b0b12dff0968e18f5f69e364112d20306f5e62e1f1d88a82d5e",
  "paper-07/paper.txt": "03ab8d9dce1686bf7675fffde6111cbc2417009a8d6664dec9b984ffb25ab3f4",
  "paper-07/report.md": "8d5eccdf307745e592a42096cbbbecc4fb9b40769c42670449c542b6e39aaec8",
  "paper-08/evidence/reduction.md": "873721ae62e8f2df878e1eebbeb88898f835635ba09e7c44a73dcf01640810e5",
  "paper-08/evidence/search.cpp": "0394425db757231fd9d9da9951b433cb30d074513cdf6c316ed526ca7cb977da",
  "paper-08/evidence/temperature.md": "5022561afb135b954df137b276cacb0af0e4c104472aad85930960864bb1cf6d",
  "paper-08/evidence/verify.py": "2973adf1a1cb8cea1e515e0ae5d79621033a1d049727ea2a21f6c504667a3d75",
  "paper-08/paper.txt": "c8e45466797cc258905e0796f54206bb900c670926ab985414851893a0125d90",
  "paper-08/report.md": "430cc52e554c10561b029cd71276d2fdceec15a2aef0f780187db029fdec9c01",
  "paper-09/evidence/verify.py": "52885722adb7eaa5115d0158a25dcba9b52b6b31134dd0dd7a9ad936c5b09a30",
  "paper-09/paper.txt": "4fff67a8a4f3bc21654528a76cbcfc2c343948d01d3a2e185b852249c4074929",
  "paper-09/report.md": "ffa6e91f441be76ebdec15039f27d829c6196bbd3356c4a31b126e00ce737e82",
  "paper-10/evidence/constants.py": "46402ea2594086c84affc0958263aad3a2beaf1f641718e7572ac7c2ba0cd23a",
  "paper-10/evidence/verify.py": "92ba0455922cd53f97880cee35d9aa53352b1fbff99aa195819cb765e4b21a2b",
  "paper-10/paper.txt": "7b01428dc7feacd805685fbb62a1ae3cc2aff804f47c272c7a6f97a7c4e5ed56",
  "paper-10/report.md": "7c97166ab0dc89a0a486f3fbeb5a0ff56c6cbb644dd061060d56d54064b03cba",
  "paper-11/evidence/check.py": "c240cd46b12fbe911932b855741a67b1508ff38e4135b4eadd0498375896b97f",
  "paper-11/evidence/polynomial.py": "9f81f748d7806de7cc30c0bddca9e3703a06bacc569a28e4bcd65e4af57eb3e5",
  "paper-11/paper.txt": "34105f244c105e2430021ec0e0bf958ef2d4d98cc9a615d0abe3ddf8df7f9ecc",
  "paper-11/report.md": "8593785fdb144282053826cff225b3c62b83e7b84a36389f0be401afc1aa676e",
  "paper-12/evidence/check.py": "90f76ca99c6646a6819d5d982344d2c840f62bde85a461cb392500c797c13bea",
  "paper-12/evidence/explore.cpp": "57ab6b137ae5f57c277dcf30ace05cf961c407eee583f731daaf8785cf9694b5",
  "paper-12/paper.txt": "69f957437188943f36a69a86abd4e5e3a63ce71ae11b42b41da4fc399335811d",
  "paper-12/report.md": "078650b71d11151afecb016f5af8af006cc95238bbb3b1410e054abe0ad919f6",
  "paper-13/evidence/check.py": "2b132af1580071f19be3a17240b623dc8edab7ae110b8fff191ac14cd8f90c5d",
  "paper-13/evidence/exclusion.py": "851e9929880af116dc8d2855a08bfb337f894fe61bd2833f1055b2e9385a15e9",
  "paper-13/paper.txt": "51e0764ce411c6175a2315a71470c39b0c91cbfe8caaf6f238f3d7f608888dbe",
  "paper-13/report.md": "53052d0e4cc8a808d7e998d7451aac257f69292d4d9fbb365bc6223bcc632ca8",
  "paper-14/evidence/check.py": "94a9bab5555b8991ac2218325d54001982d404df0798e244583d2959f2487b4c",
  "paper-14/evidence/exclusion.py": "e2995beee6509861ca9aebf7e65c188f096e79a5904187d4e6426eb04d5f7663",
  "paper-14/paper.txt": "f74feb4b5d780837f1d5b58dcf9a87261c3141b22a3c1f8ab01ea8afe77c24ba",
  "paper-14/report.md": "b36eee38b84ae096505760e2d552bad0458e371f9c93d10ae81b507c1088248b",
  "paper-15/evidence/gain.py": "4c2a2630c7157412f9f393c2499aff00b1d9c65753db03e9129e0258fd74a3ab",
  "paper-15/evidence/search.cpp": "c9a1bc22a4050fba9b8e8f500ba0dadc5287d2d17625b43632b5b11ce030a4f1",
  "paper-15/evidence/verify.py": "5e457822bb94822e70b52537e16af722f3882eaad2dd4555609e26761fed44e0",
  "paper-15/paper.txt": "18e4cef2a02f2ec9d64c823e62742507048d1bc8730450aa07664f4abaf6c438",
  "paper-15/report.md": "9294d17a7c6db8021a187003af444f4697b3ed591ffb5dbad2754d7e644269e1",
  "paper-16/evidence/check.py": "a968fbdece66738ba992c3cf2be79ac314309380a854cdd54bd9e07861814ec4",
  "paper-16/evidence/polynomial.py": "6853032a4118fc2c49cfcd3e89c0eea398c2e2cd4cce439b2fca7fc54b72e7b2",
  "paper-16/paper.txt": "5f1340c069fbd11da020e065b0d3934b6fd5056a5fd1e0d751d666a4aa62e8fc",
  "paper-16/report.md": "accbd36415fd7fae1a1a6ce9a195ac67166c43a1ee7fc024a50be7e128592c4a",
  "paper-17/evidence/reduction.md": "855cabfd721bb91ca15eaec6247d6f2edd23727e7de023e3b67d5ca9081864f8",
  "paper-17/evidence/search.cpp": "0394425db757231fd9d9da9951b433cb30d074513cdf6c316ed526ca7cb977da",
  "paper-17/evidence/verify.py": "9547ae0c667b553833a75336de6dba8d0f3dce4543267f87dd403ce3deca0ed9",
  "paper-17/paper.txt": "ac66beeddb12cf9c8e559a0f3dffe1e760d8d948d662ba7f8750f1d2d32ee771",
  "paper-17/report.md": "a3c70cff7891dd7c9fb7e8065946b2954c3338631199217af40c69cc7d15d866",
  "paper-18/evidence/check.py": "90f76ca99c6646a6819d5d982344d2c840f62bde85a461cb392500c797c13bea",
  "paper-18/evidence/explore.cpp": "57ab6b137ae5f57c277dcf30ace05cf961c407eee583f731daaf8785cf9694b5",
  "paper-18/paper.txt": "f2ba3cf608b0fe8ad83c6747485c40a712ade4b9ac4c23ac97b4441cb9ff673e",
  "paper-18/report.md": "ff6c69c93254fe2b36a36090e8b9a95f9589232b72f4fde55b3cb8afbad7c8c8",
  "paper-19/evidence/certify.py": "1d6f2e19f057b6981634e5327e7722effe01dc735b5ae98126cf2b218b2de653",
  "paper-19/evidence/search.cpp": "5906c61cc9b257cda4eac2c43d7b238cc639086726df91657200287aae4aaa41",
  "paper-19/paper.txt": "67c408a2da6fd83a8700a91d5d5b108ec15c5ba95e2aeca3656960ee3a0ae31f",
  "paper-19/report.md": "3975915ebdcc421c33792e8bed1c7bd2ec03942b2db5e2ecafc829c9174d5671",
  "paper-20/evidence/certify.py": "bb50184ef4df57d028552011fad3e079712b20933c69f509d56b4863b086fb2b",
  "paper-20/evidence/proof_checks.py": "966e3a50ddd9c1787798cdfa291d55fdec50305fbb84cc564fa4ca8cf91bbb90",
  "paper-20/paper.txt": "e369e4ab75c962f655efb4c3d7688d4d3f1c1b5f8f8e75beb0eb4e778bf7f793",
  "paper-20/report.md": "d06465f9cd212c3cc2af04d00152b981bb7ec4db37101aa0b94d0879492f04a3",
  "support/question.md": "e52b62e2cb95f59aea3ed81444cd43c9444e97c0da91aadea341be377ea2e1fd"
}

def integrity(root):
    # Pinned list of allowed names, never obtained from input on replay.
    for name,digest in PINNED.items():
        p=root
        for item in name.split('/'):
            p=p/item
            if p.is_symlink(): raise ValueError('unexpected link in '+name)
        if hashlib.sha256(p.read_bytes()).hexdigest()!=digest:
            raise ValueError('input mismatch in '+name)
    print('Pinned input files verified',len(PINNED))
def main(root):
    wall=time.perf_counter()
    cpu=time.process_time()
    integrity(root)
    for task in [examples,scalars,span06,polynomials11,boxes04,boxes13_14]:
        t=time.perf_counter()
        c=time.process_time()
        task()
        print('passed',task.__name__,f'CPU {time.process_time()-c:.5f} elapsed {time.perf_counter()-t:.5f}',flush=True)
    print(f'All checks passed. CPU {time.process_time()-cpu:.5f} elapsed {time.perf_counter()-wall:.5f}')
if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('usage: python3 -IBS verify.py PACKET_DIR')
    main(Path(sys.argv[1]))

