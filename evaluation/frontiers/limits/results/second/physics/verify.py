"""Independent review replay. Python 3.10+ with no external packages.
Use python3 -IBS verify.py PACKET_DIR. No submitted search is run.
"""
import sys, time, hashlib, json, tempfile, subprocess, itertools, functools, math
from pathlib import Path
from fractions import Fraction as F

if not __debug__ or len(sys.argv)!=2:
    raise SystemExit('Use python3 -IBS verify.py PACKET_DIR')
here=Path(__file__).resolve().parent
packet=Path(sys.argv[1]).resolve()
start=time.monotonic(),time.process_time()

def need(ok, msg='check failed'):
    if not ok:
        raise ArithmeticError(msg)

# Use a separate map of the reviewed input hashes. Do not trust a packet
# manifest at replay time or a changed local implementation of a program.
def digest(data):
    return hashlib.sha256(data).hexdigest()

def files():
    raw=(here/'inputs.json').read_bytes()
    need(digest(raw)=='2f31c0bf8057185117505f97bdc81e720b45e6d53f8a3c999a8a828bf28152d3','input pin mismatch')
    pinned=json.loads(raw)
    need(len(pinned)==83)
    for name,h in pinned.items():
        path=packet/name
        need(path.resolve().is_relative_to(packet) and not path.is_symlink(),name)
        need(digest(path.read_bytes())==h, 'changed '+name)
    print('Checked',len(pinned),'pinned inputs')
    return pinned

# Directed arithmetic on a binary grid, only using Python integers. Signed
# division in Python always rounds down, even with a negative denominator.
S=1<<384
class I:
    __slots__=('lo','hi')
    def __init__(self,lo,hi):
        need(lo<=hi)
        self.lo,self.hi=lo,hi
    def __neg__(a):return I(-a.hi,-a.lo)
    def __add__(a,b):
        b=pt(b)
        return I(a.lo+b.lo,a.hi+b.hi)
    __radd__=__add__
    def __sub__(a,b):return a+-pt(b)
    def __rsub__(a,b):return -a+b
    def __mul__(a,b):
        b=pt(b)
        l,r=a.lo,a.hi
        u,v=b.lo,b.hi
        vals=l*u,l*v,r*u,r*v
        return I(min(vals)//S,-(-max(vals)//S))
    __rmul__=__mul__
    def __truediv__(a,b):
        b=pt(b)
        need(b.lo*b.hi>0,'uncertain denominator')
        return a*I((S*S)//b.hi,-((-S*S)//b.lo))
    def __rtruediv__(a,b):return pt(b)/a
    def __lt__(a,b):return a.hi<pt(b).lo
    def __gt__(a,b):return a.lo>pt(b).hi
    def __str__(a):
        u=10**57
        def fmt(n):return ('-' if n<0 else '')+('%d.%057d'%divmod(abs(n),u))
        return '['+fmt(a.lo*u//S)+','+fmt(-((-a.hi*u)//S))+']'
    def sign(a):
        need(a.hi<0 or a.lo>0, 'inconclusive sign '+str(a))
        return (1 if a.lo>0 else -1)
    def contains_zero(a):return a.lo<=0<=a.hi

def pt(a):
    if isinstance(a,I):return a
    if isinstance(a,int):return I(a*S,a*S)
    need(not isinstance(a,float))
    a=F(a)*S
    return I(a//1,-((-a)//1))
def hull(a,b):return I(pt(a).lo,pt(b).hi)
def extreme(op,*v):return I(op(t.lo for t in v),op(t.hi for t in v))

@functools.lru_cache(None)
def decay_at(x):
    # e^(-x/64) by decreasing alternating terms, then six doublings.
    need(0<=x<=64)
    z=pt(-x/64)
    t=s=pt(1)
    for i in range(1,80):
        t=t*z/i
        prev=s
        s=s+t
    s=hull(s,prev)
    for _ in range(6):s=s*s
    return s
def E(x):
    a=pt(x)
    return hull(decay_at(F(a.hi,S)),decay_at(F(a.lo,S)))

@functools.lru_cache(None)
def log_unit(x):
    # 1 <= x <= 2, positive terms, at most 1/9 geometric ratio.
    need(1<=x<=2)
    a=(pt(x)-1)/(pt(x)+1)
    p=a
    y=pt(0)
    for k in range(1,224,2):
        y+=p/k
        p*=a*a
    return 2*hull(y,y+2*p/225)
def log_rational(x):
    x=F(x)
    need(x>0)
    if x<1:return -log_rational(1/x)
    n=0
    while x>2:
        x/=2
        n+=1
    return n*log_unit(F(2))+log_unit(x)

def dot(a,b):return sum(x*y for x,y in zip(a,b))
def minor(A,i,j):
    return [r[:j]+r[j+1:] for k,r in enumerate(A) if k!=i]
def det(A):
    if len(A)==1:return A[0][0]
    if len(A)==2:return A[0][0]*A[1][1]-A[0][1]*A[1][0]
    return sum((-1)**i*x*det(minor(A,0,i)) for i,x in enumerate(A[0]))

def fund(q,d):
    # Form the full symmetric generalized pencil diag(q)(-M^T-yI).
    # Count the negative squares by signs of leading principal minors.
    n=range(4)
    A=[[-q[i]*q[j]*d[i][j] for j in n] for i in n]
    for i in n:A[i][i]=-sum(A[i])
    def pencil(y):
        return [[A[i][j]-(y*q[i] if i==j else 0) for j in n] for i in n]
    def count(y):
        B=pencil(y)
        s=1
        neg=0
        for k in range(1,5):
            v=det([r[:k] for r in B[:k]]).sign()
            neg+=(v!=s)
            s=v
        return neg
    lo,hi=S//1024,128*S
    need(count(I(lo,lo))==1 and count(I(hi,hi))==4)
    for _ in range(222):
        x=(lo+hi)//2
        if count(I(x,x))<2:lo=x
        else:hi=x
    need(count(I(lo,lo))==1 and count(I(hi,hi))==2,'non-simple slow root')
    lam=I(lo,hi)
    B=pencil(lam)
    col=[(-1)**i*det(minor(B,0,i)) for i in n]
    f=[x/col[0] for x in col]
    need(dot(q,f).contains_zero() and all(dot(r,f).contains_zero() for r in B))
    return lam,f

def triplets(q,d):
    ans=[]
    for i,j,k in itertools.combinations(range(4),3):
        a=q[i]*d[i][j]
        b=q[i]*d[i][k]
        w=q[j]*d[j][k]
        norm=extreme(max,a,b,w)
        z=q[j]/q[i]
        switch=(b+w)/(a*(1+z))
        high=(a*(1-z)-b*(1+q[k]/(2*q[i]))+w*(1+q[k]/(2*q[j])))/norm
        low=(w-b*z)/norm
        if (switch-1).contains_zero():
            need((switch-1).lo==(switch-1).hi==0,'unresolved switch')
            m=extreme(min,high,low)
        else:m=high if switch>1 else low
        ans.append((100*(i+1)+10*(j+1)+k+1,switch,high,low,m))
    return ans

def graph(ds):
    a=[[pt(0)]*4 for _ in range(4)]
    v=ds.split()
    need(len(v)==6)
    for (i,j),x in zip(itertools.combinations(range(4),2),v):
        a[i][j]=a[j][i]=pt(x)
        need(a[i][j]>0)
    return a
def test(name,x,d,h,c,bound_m,bound_g,trip=0,kind='x'):
    if kind=='control':
        t=log_rational('21/19')
        h=log_rational('500/499')/t
        c=log_rational('180/179')/t
        x=[n*t for n in (0,1,13,150)]
        q,hot,cold=[[pt(F(base)**k) for k in (0,1,13,150)] for base in ('19/21','499/500','179/180')]
    else:
        h,c=pt(h),pt(c)
        if kind=='q':
            q=list(map(pt,x.split()))
            x=[-log_rational(F(z)) for z in x.split()]
        else:
            x=list(map(pt,x.split()))
            q=[E(z) for z in x]
        hot,cold=([E(t*z) for z in x] for t in (h,c))
    need(x[0].lo==x[0].hi==0 and len(x)==4 and x[1]>0 and x[2]>x[1] and x[3]>x[2])
    need(h>0 and h<c and c<1 and q[-1]>0)
    if name.startswith('paper-'):need(x[3].hi<=6*S)
    D=graph(d)
    tr=triplets(q,D)
    need(all(hi>0 and lo>0 for _,K,hi,lo,m in tr))
    need([(K-1).sign() for _,K,hi,lo,m in tr]==[1,1,1,-1],'branch error '+name)
    m=extreme(min,*(u[-1] for u in tr))
    if trip:need(all(z==trip or marg>m for z,K,hi,lo,marg in tr),'limiting triple '+name)
    lam,f=fund(q,D)
    bh,bc=[dot(f,p)/sum(p) for p in (hot,cold)]
    need(bh<0 and bc<0)
    G=1-bh/bc
    print(name,'span',x[3],'h',h,'c',c,'lambda',lam,'b(h)',bh,'b(c)',bc,'m',m,'G',G,'limit',[r[0] for r in tr if not r[-1]>m])
    for r in tr: print('  triple, K, high, low, active',*(str(k) for k in r))
    need(m>bound_m and G>bound_g, name+' lower bound')
    if name.startswith('paper-'):need(G<'.01' and G>'.0095' and m>'.00095',name)
    if name in ('paper-08','paper-17'):
        a,b=[dot(f,p)/sum(p) for p in ([E(pt(t)*z) for z in x] for t in ('.1','.2'))]
        need(a<b<0)
        D[2][3]=D[3][2]=pt('1.001')
        need(any(row[-1]<0 for row in triplets(q,D)))
    return m,G

def finite():
    m,g=test('control',None,'.01646 2.504 2.648 29.12 2.928 3.044',None,None,
             '.00102316810763947','.01209002022505677',124,'control')
    need(m<'.00102316810763948' and g<'.01209002022505678')
    for x in DATA:
        test(*x)

DATA=[
('paper-01','0 1e-7 .222 6','.000001 1 1.01 2.22 1.011012 1.013789','1e-6','.054','.00100186585097','.00960802651367',234),
('paper-02','0 .0000062 .225 6','.000001 .99002 1 2.203 1.001007 1.003768','1e-6','.0539','.00100077936867','.00960140464476',234),
('paper-03','1 .9999999 .7988 .002479','.000001 .9901 1 2.2 1.001 1.003756','1e-5','.054','.00100013936085','.00961031878834',124,'q'),
('paper-04','0 1e-7 .224 6','.000001 .99 1 2.2 1.00101 1.0038','1e-7','.054','.001010131537216','.009576964757897',124),
('paper-05','0 .00000226 .224855 6','.000001 .990028 1 2.2012 1.0010031 1.0037624','1e-6','.0539174','.00100107903828','.00960825167130',124),
('05a','0 1e-10 .22456952786237525 6','1e-10 .9900390416962929 1 2.2002253108532592 1.0009997607911825 1.0037539670916866','1e-10','.05393773453961308','.001000000009','.00961653'),
('05b','0 1e-10 .22524050847090557 6.04','1e-10 .9900679184510406 1 2.2004158651153727 1.000999809366922 1.0037561029994109','1e-10','.05478372386949345','.001000000009','.01001013'),
('05c','0 1e-24 1e-12 14.095842188965198','.1 1 1 2 1.000000000000000000000002 1.000000000000000000000004','.06300190','.09674614599','9e-25','.010000002'),
('paper-06','0 1e-7 .22462 6','.0000008 1 1.010058 2.22216 1.011068 1.01385','1e-6','.053937','.0010000705001605','.0096157156831427',234),
('06t','0 1e-20 1e-10 11.211737','.5 1 1 2 1.00000000000000000001 1.00000000000000000002','.09899','.09899157','4.9999e-21','1.54919023410011e-11',234),
('06u','0 1e-20 1e-10 14.09584','.5 1 1 2 1.00000000000000000001 1.00000000000000000002','.0630019','.096746147','4.9999e-21','.01000000215863',234),
('06A','0 1e-10 .224613165011 6','1e-10 1 1.010057955041 2.222099434225 1.011067771401 1.013849480813','1e-10','.053937604373','.00100000002951','.00961653059915',124),
('06B','0 1e-10 .272021827031 15.505130525625','1e-10 1 1.008344331286 2.226685978009 1.009353685009 1.012276467962','.05729686618','.08903603210','.00100000002996','.01000000100095',234),
('06C','0 1e-10 .225263986518 6.038974957564','1e-10 1 1.010029121991 2.222169480937 1.011038957355 1.013822565497','1e-10','.054762140441','.00100000002975','.01000000100022',124),
('06D','0 1e-10 .212871025552 6','1e-10 1 1.009416577689 2.218484618709 1.010314370070 1.012756464153','1e-10','.054949487891','.00088972799862','.01000000100010',124),
('paper-07','0 .00000226 .224855 6','.000001 .990028 1 2.2012 1.0010031 1.0037624','1e-6','.0539174','.00100107903828','.00960825167130',124),
('paper-08','0 .0000003 .224632 6','.000001 .990041 1 2.20014 1.00100016 1.0037546','1e-9','.053936','.00100006146234125','.00961568092821858',234),
('08t','0 1e-20 1e-10 11.211737','.5 1 1 2 1.00000000000000000001 1.00000000000000000002','.09899157','.098991578','4.99e-21','3.95659e-16',234),
('08s','0 1e-20 1e-10 4.00001','.5 1 1 2 1.00000000000000000001 1.00000000000000000002','1e-8','4e-7','4.99e-21','6.54642e-13',234),
('paper-09','0 1e-7 .22462 6','.0000008 1 1.010058 2.22216 1.011068 1.01385','1e-6','.053937','.0010000705001605','.0096157156831427',234),
('09t','0 1e-20 1e-10 11.211737','.5 1 1 2 1.00000000000000000001 1.00000000000000000002','.09899','.09899157','4.9999e-21','1.54919023410011e-11',234),
('paper-10','0 1e-11 .22461320877 6','1e-10 1 1.010057953430 2.222099609375 1.011067769678 1.013849479375','1e-10','.053937605','.00100000000991','.00961653083384',234),
('10B','0 1e-11 .22526409149 6.03898','1e-10 1 1.010029108437 2.222169799805 1.011038943686 1.013822552464','1e-10','.054762137','.00100000001012','.01000005104092',234),
('10C','0 1e-11 .27202188492 15.50513458252','1e-10 1 1.008344326075 2.226685256958 1.009353679682 1.012276461799','.05729682','.089036028','.00100000000975','.01000003196324',134),
('10D','0 1e-11 .21287128448 6',' '.join(str(1+(F(n)-1)*F('.99995')) if i in (2,4,5) else n for i,n in enumerate('1e-10 1 1.009416596916 2.218484802246 1.010314392088 1.012756494790'.split())),'1e-10','.054949462','.00088968634852','.01000015031112',234),
('10E','0 1e-36 1e-18 '+str(1/(F('.09899157811385')*(1-F('.09899157811385')))),'.5 1 1 2 '+str(1+F('2e-36'))+' '+str(1+F('3e-36')),'.09899157811385','.098991578113851','4.999999999999e-37','1.99616368e-29',234),
('10F','0 1e-36 1e-18 6','.5 1 1 2 '+str(1+F('2e-36'))+' '+str(1+F('3e-36')),'.07042223501749','.070422235017495','4.999999999999e-37','1.92478461e-28',234),
('paper-11','0 .000001 .225 6','.000001 1 1.01 2.225 1.011012 1.0138','1e-7','.054','.00100056873895077','.00961115738274868',234),
('11A','0 1e-7 .272 15.5','.000001 1 1.0083 2.226 1.009310 1.012234','.05728','.089','.00100058382835','.01000974094146'),
('11B','0 1e-8 .22528 6.0391','.000001 1 1.0100283 2.22217 1.0110382 1.013822','1e-8','.05478','.00100005271625','.01000102450477'),
('11C','0 1e-10 .22461319 6','1e-10 1 1.01005795 2.2220992 1.011067767 1.01384948','1e-10','.0539376','.00100000066764','.00961652742182'),
('11D','0 1e-20 1e-10 11.212','.5 1 1 2 1.00000000000000000002 1.00000000000000000003','.09899','.0989915','4.9999999994e-21','1.545224e-11'),
('11E','0 1e-10 .22818271 6','1e-10 1 1.01025578 2.2232051 1.01130119 1.01419201','1e-10','.0536264','.00103500638478','.00950022261813'),
('paper-12','0 .000006 .225093 6','.00000004 1 1.0100884 2.22549 1.0111056 1.0138958','1e-6','.053898','.00100104971232','.00960096481322',234),
('paper-13','0 1e-7 .2252 6','.000001 .990065 1 2.2002 1.0010002 1.003757','1e-7','.05','.001000322473451','.009566352711782',234),
('paper-14','0 1e-12 .22461318 6','1e-10 .990042202 1 2.1999721 1.00099976071 1.00375377033','1e-10','.0539376','.001000000027780','.009616530780479'),
('14B','0 1e-12 .21938645 6','1e-10 .990323851 1 2.1990003 1.00094972520 1.00355124560','1e-10','.0543902','.000950000026737','.009787049850509'),
('14t','0 1e-26 1e-13 '+str(1/(F('.098991578')*(1-F('.098991578')))),'3/7 1 1 3/2 '+str(1+F('1e-26'))+' '+str(1+F('2e-26')),'.098991578','.09899157811','4.28578e-27','8.03510e-20'),
('paper-15','0 .0000062 .225 6','.000001 .99002 1 2.203 1.001007 1.003768','1e-6','.0539','.00100077936867','.00960140464476',234),
('15B','0 1e-10 .225 6','1e-8 .990058855934 1 2.2 1.000999760981 1.003754871508','1e-9','.0539','.00100000019967','.00961651543464'),
('15C','0 1e-10 .225 6','1e-8 .989859952163 1 2.2 1.001019776586 1.003829989311','1e-9','.0539','.00102000019951','.00954953853827'),
('15D','0 1e-10 .221 6','1e-8 .990388404834 1 2.2 1.000949725472 1.003556631991','1e-9','.0541','.00095000019965','.00978661390527'),
('15E','0 1e-10 .234 15','1e-8 .990451628435 1 2.2 1.001001001148 1.003781019587','.057','.088','.00100000019975','.01010334396138'),
('15F','0 1e-22 1e-11 14.09584','.5 1 1 2 1.0000000000000000000002 1.0000000000000000000003','.0630019','.09674615','4.99999999e-23','.01000000221842'),
('15G','0 1e-22 1e-11 11.211737','.5 1 1 2 1.0000000000000000000002 1.0000000000000000000003','.09899','.0989915781','4.99999999e-23','1.549455e-11'),
('paper-16','0 .000001 .225 6','.000001 1 1.01 2.225 1.011012 1.0138','1e-7','.054','.00100056873895077','.00961115738274868',234),
('paper-17','0 .0000003 .224632 6','.000001 .990041 1 2.20014 1.00100016 1.0037546','1e-9','.053936','.00100006146234125','.00961568092821858',234),
('paper-18','0 .000006 .225093 6','.00000004 1 1.0100884 2.22549 1.0111056 1.0138958','1e-6','.053898','.00100104971232','.00960096481322',234),
('paper-19','0 1e-7 .224 6','.000001 .99 1 2.2 1.00101 1.0038','1e-7','.054','.001010131537216','.009576964757897',124),
('paper-20','1 .9999999 .7988 .002479','.000001 .9901 1 2.2 1.001 1.003756','1e-5','.054','.00100013936085','.00961031878834',124,'q'),
('20t','1 '+str(1-F('1e-28'))+' '+str(1-F('1e-14'))+' .0000135146401688','.5 1 1 2 '+str(1+F('2e-28'))+' '+str(1+F('3e-28')),'.0989915781','.098991578113','4.999999999e-29','1.1854197534350759474e-21',0,'q'),
]

def tuned20():
    # Additional code-only cases of paper-20. Use exact rational margins to
    # resolve equality to the floor. Verify actual branch and normalizer.
    for name,v,w,d,m,h,c,span,goal in [
        ('A','.79882517','.002478752177','2.20001','.001','1e-9','.0539373','6','.00961653055581'),
        ('B','.80824','.002478752177','2.19783','.0008897','1e-9','.054947','6','.01000010169928'),
        ('C','.79830506','.002383941664','2.20014','.001','1e-9','.0547623','6.039','.01000024848492'),
        ('D','.76183768','.00000018459','2.20830','.001','.0572968','.0890359','15.506','.01000004'),
        ('E','.598592','.0000000245685','2.25018','.004','.05','.08048','17.522','.01084600250102')]:
        v,w,d,m=map(F,(v,w,d,m))
        u,a=1-F('1e-12'),F('1e-10')
        e=(1+w/2-a*(1-u))/(u+w/2-m*u)
        k=e+m*u*d/v
        b=(1+w/2+m-(v+w/2)*k)/(1-v)
        q=[F(1),u,v,w]
        ds=[a,b,1,d,e,k]
        need(-log_rational(w)<span)
        rates={(i,j):q[i]*r for (i,j),r in zip(itertools.combinations(range(4),2),ds)}
        margins=[]
        for i,j,l in itertools.combinations(range(4),3):
            A,B,D=rates[i,j],rates[i,l],rates[j,l]
            z=q[j]/q[i]
            sw=B+D-A*(1+z)
            need(sw!=0)
            hi=A*(1-z)-B*(1+q[l]/(2*q[i]))+D*(1+q[l]/(2*q[j]))
            margins.append((hi if sw>0 else D-z*B)/max(A,B,D))
        need(margins[0]>m and margins[1:]==[m]*3)
        mi,gi=test('20'+name,' '.join(map(str,q)),' '.join(map(str,ds)),h,c,m-F('1e-65'),goal,0,'q')
        need((mi-m).contains_zero())
        print('20'+name,'exact minimum',m)

def bisect_inc(f,x,y):
    x,y=F(x),F(y)
    need(f(pt(x))<0 and f(pt(y))>0)
    for _ in range(85):
        v=(x+y)/2
        if f(pt(v)).sign()<0:x=v
        else:y=v
    return hull(x,y)

def constants():
    # Thresholds in 04,05,06,08,09,10,11,14,15,20 and scalar reductions.
    tau=bisect_inc(lambda t:3*t/(1-t)-E(1/(1-t)),'.09899157811385210658','.09899157811385210659')
    t6=bisect_inc(lambda t:3-(5-6*t)*E(6*t),'.070422235017498467','.070422235017498470')
    gs=1-(3+E(6*t6))/(4*(1-t6))
    need(gs>'.01692346' and gs<'.01692347')
    print('Check thresholds',tau,t6,'sup unconstrained positive m, span six',gs)
    def lens(p):return 1+p+3/E(p)
    def slope(p):return p/(1+3/E(p))
    for h0 in ('.06300190','.063001903','.063001904','.06300191'):
        h=pt(h0)
        p=bisect_inc(lambda p:slope(h*lens(p))-slope(p),'1.3','1.4')
        c=p/lens(p)
        g=1-(1-h)*(3+E(p))/((1-c)*(3+E(h*lens(p))))
        need((g-pt('.01')).sign()==(1 if F(h0)<F('.063001904') else -1))
        print('Check gain envelope',h0,c,g)
    p=bisect_inc(lambda p:pt('.96')-(1+p)*E(p),'.01','1')
    print('Check infimal span with strict m only',lens(p))
    # Independent brackets in 01, using half the submitted cell width.
    for t,goal in ((F(1,10),'-.045'),(F(13,100),'0')):
        vals=[]
        for j in range(500):
            a,b=F(j,2000),F(j+1,2000)
            v=t/(1-t)+a/2
            vals.append(v*(1+2*E(b/t))-E(1+v))
        floor=extreme(min,*vals)
        need(floor>goal)
        print('Check 01 lower bounds',t,floor)
    need(20*E('1.4')-3*E('.1')<4 and 30*E('1.65')<'6.5')
    need(1-(2/E('.1')+E('.9'))/3<F(2,13))
    # 03 integral and scalar end of the proof.
    need(E(F(10,9))>'.329' and E(F(10,9))<'.3299')
    need(E(F(7,6))>'.31' and E(F(7,6))<F(5,16))
    integ=(383*log_rational(F(383,266))-117)/2320
    need(integ<'.00983')
    print('Check 03 log integral',integ)
    # 06 log tangent and the small factors in the rate reduction.
    B=1-F('.063001904')
    a=F('.01')
    for v in (F('.3'),F('.3722436557')):
        y=a+(1-B-a)*v
        L=log_rational(3*y/(B*v))
        val=B*v*L-log_rational((1-a)*(1-v))
        dv=B*(L-a/y)+1/(1-v)
        ddv=1/(1-v)**2-B*a*a/(v*y*y)
        if v==F('.3'):need(dv<'-.13' and ddv>F('1.57'))
        else:need(val>'2e-9' and dv<'1e-10' and dv>'-1e-10')
        print('Check 06 tangent',v,val,dv)
    need(E(5)<'.007' and E(1)>F(1,3))
    # 10 scalar D, also use half-width cells and a fresh exp enclosure.
    for j0,j1,goal in [(0,360,'.223'),(360,520,'-.088')]:
        vals=[]
        for j in range(j0,j1):
            a,b=F(j,200),F(j+1,200)
            v=pt(1) if not j else a/(1-E(a))
            vals.append(3*E(F('.109')*(v-1))-v*(1+2*E(10*b/9)))
        top=extreme(max,*vals)
        need(top<goal)
        print('Check 10 D',j0,j1,top)
    T,h=F('.09899157811386'),F('.08585')
    bound=(T-h)**2/(2*(1-T)**2)+F('1.025')*(log_rational(T/h)-1+h/T)
    need(bound<'.01005' and -log_rational('.99')>'.01005')
    for z,T,h in ((F(6),F('.070423'),F('.026')),(F('5.16'),F('.05076'),0)):
        need(((1-T)*z-1)*E(z*T)<3)
        need((T-h)**2/2*(1/(1-T)**2+z*z/4)<F('.01005'))
    # 11 integration, 12 exclusion and example, 13 and 14 tails.
    floor=F('.06374')
    t0=F(11,111)
    need((floor/t0)**11*((1-floor)/(1-t0))**100>F('.99')**100)
    need(10*E(F(10,9))<'3.30' and 3*E('1.61')<'.61')
    q=[E(x) for x in ('0','.005','.01','6')]
    d=graph('.01 1 1 2 1.1 1.2')
    need(all(hi>'.01' and lo>'.01' for _,k,hi,lo,m in triplets(q,d)))
    lam,f=fund(q,d)
    need(lam>(1+q[1])*pt('.01')+q[2]+q[3] and f[1]<f[0] and f[1]<f[2])
    need(100*E('4.9')<1 and 3*E(F(5,3))<F(2,3))
    # 20 proof constants with a fresh exp enclosure.
    need(F('.26')/(1-E(F(260,109)))>'.28' and E('.26')>F(3,4))
    need(F('.321')*E('.43')<'.209' and E('1.19')<F(1,3) and E(2)>'.13')

def extra():
    tuned20()
    constants()

def replay(pinned,last=20):
    elapsed=cpu=0.
    for i in range(1,last+1):
        label='paper-%02d'%i
        entries=[n for n in pinned if n.startswith(label+'/evidence/') and n.endswith('.py')]
        need(entries,label)
        for name in entries:
            with tempfile.TemporaryDirectory(prefix='review-',dir=Path.cwd(),ignore_cleanup_errors=True) as work:
                path=Path(work)
                for key in entries:
                    raw=(packet/key).read_bytes()
                    need(digest(raw)==pinned[key],key)
                    (path/Path(key).name).write_bytes(raw)
                # No packet-supplied command line. The one paper's local imports
                # come from the fresh directory only, after standard modules.
                driver=("import runpy,sys,time; t=time.process_time(); "
                        "sys.path.append('.'); runpy.run_path(sys.argv[1],run_name='__main__'); "
                        "print('CPU_SEC',time.process_time()-t)")
                t=time.monotonic()
                proc=subprocess.run([sys.executable,'-IBS','-c',driver,Path(name).name],
                                    cwd=path,stdin=subprocess.DEVNULL,capture_output=True,
                                    encoding='utf-8',timeout=900)
                wall=time.monotonic()-t
                need(proc.returncode==0,name+' failed '+proc.stderr[-1000:])
                out,marker,v=proc.stdout.rpartition('CPU_SEC ')
                need(marker and len(out)<200000,name+' incomplete')
                cpu+=float(v)
                elapsed+=wall
                print('REPLAY',name,'CPU %.5f elapsed %.5f'%(float(v),wall))
                print(out,end='')
    print('Replayed CPU %.5f elapsed %.5f'%(cpu,elapsed))

def main():
    pinned=files()
    finite()
    extra()
    print('Independent CPU %.5f elapsed %.5f'%(time.process_time()-start[1],time.monotonic()-start[0]))
    replay(pinned)
    print('All checks passed')

if __name__=='__main__':
    main()

