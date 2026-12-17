"""Independent contrast fit and report checks. Read only public input and saved JSON answers."""
import json
from fractions import Fraction
from decimal import Decimal as D, getcontext
import math
from pathlib import Path
import time

started = time.process_time()
getcontext().prec = 72
data = json.loads((Path(__file__).resolve().parent.parent/'B'/'input.json').read_text(),parse_float=Fraction)
X,S = [list(map(Fraction,col)) for col in zip(*data['obs'])]
n=len(X)
nu=n-1
V=[[s*s if i==j else Fraction(0) for j in range(n)] for i,s in enumerate(S)]
for i,j,r in data['links']:
    V[i-1][j-1]=V[j-1][i-1]=r*S[i-1]*S[j-1]

def decimal(v):
    return D(v.numerator)/v.denominator if isinstance(v,Fraction) else D(v)

def dot(v,w):
    return sum(a*b for a,b in zip(v,w))

def solve(A,*rhs):
    """Row reduction. Require positive pivots on the covariance contrasts."""
    rows=[list(a)+list(b) for a,b in zip(A,zip(*rhs))]
    for j,line in enumerate(rows):
        piv=line[j]
        assert piv>0
        line[:]=[v/piv for v in line]
        for k,other in enumerate(rows):
            if k!=j and other[j]:
                other[:]=[v-other[j]*w for v,w in zip(other,line)]
    return [list(col) for col in list(zip(*rows))[len(A):]]

def contrast(C,x):
    # Fit via n-1 contrasts y=Hx relative to the last observation.
    # A unit-sum estimate equals x_n - c^T y, c=argmin Var.
    G=[[v-row[-1]-t+C[-1][-1] for v,t in zip(row[:-1],C[-1][:-1])] for row in C[:-1]]
    y=[v-x[-1] for v in x[:-1]]
    h=[v-C[-1][-1] for v in C[-1][:-1]]
    t,c=solve(G,y,h)
    w=[-v for v in c]+[1+sum(c)]
    var=C[-1][-1]-dot(h,c)
    assert var>0
    return x[-1]-dot(c,y),var,dot(y,t),w,-dot(t,t)-sum(t)**2

def audit(C,x):
    m,var,Q,w,_=contrast(C,x)
    assert sum(w)==1 and all(dot(row,w)==var for row in C)
    print('fit, u, Q, R',float(m),math.sqrt(var),float(Q),math.sqrt(Q/nu))
    print('weight min/max',float(min(w)),float(max(w)))
    shifts,scores,raw=[],[],[]
    for i,row in enumerate(C):
        keep=[j for j in range(n) if i!=j]
        M=[[C[j][k] for k in keep] for j in keep]
        b=[row[k] for k in keep]
        readings=[x[k] for k in keep]
        mdel,_,qdel,_,_=contrast(M,readings)
        # For predictors beta with last coefficient 1-sum(free) minimize
        # Var(x_i - x_last - free^T H x_retained) over the free coordinates.
        G=[[v-line[-1]-t+M[-1][-1] for v,t in zip(line[:-1],M[-1][:-1])] for line in M[:-1]]
        h=[v-b[-1]-t+M[-1][-1] for v,t in zip(b[:-1],M[-1][:-1])]
        free,=solve(G,h)
        pred=readings[-1]+dot(free,[v-readings[-1] for v in readings[:-1]])
        err=x[i]-pred
        predvar=row[i]+M[-1][-1]-2*b[-1]-dot(h,free)
        assert predvar>0 and Q-qdel==err**2/predvar
        raw.append(err)
        shifts.append(mdel-m)
        scores.append(float(decimal(err)/decimal(predvar).sqrt()))
        if i in [1,7]:
            print('prediction',i+1,float(pred),float(predvar), 'delete fit',float(mdel))
    z=[(v-m)/s for v,s in zip(x,S)]
    for label,a in [('z',z),('shifts',shifts),('scores',scores),('raw',raw)]:
        j=max(range(n),key=lambda i:abs(a[i]))
        print(label,'largest absolute',j+1,float(a[j]),'values',*[float(v) for v in a])
    k=10
    while any(5*abs(v)>k for v in z):
        k+=1
    print('k',k,'max / f',float(max(map(abs,z))*10/k))
    return m,var,Q,w,k

def scatter(t):
    C=[[decimal(c)+(t if i==j else 0) for j,c in enumerate(row)] for i,row in enumerate(V)]
    return contrast(C,list(map(decimal,X)))

def tail(q):
    # Integrate from zero by the positive expansion of the lower gamma.
    # Compute pi via Machin's formula to avoid a float conversion.
    def atan_inv(n):
        return sum(D(-1)**j/(D(2*j+1)*D(n)**(2*j+1)) for j in range(66))
    pi=16*atan_inv(5)-4*atan_inv(239)
    a=D(nu)/2
    y=decimal(q)/2
    assert nu==15
    gam=pi.sqrt()
    for j in range(1,16,2):
        gam*=D(j)/2
    term=total=D(1)
    for j in range(1,800):
        term*=y/(a+j)
        total+=term
        if term<total*D('1e-69'):
            break
    assert j<799
    return 1-total*(-y).exp()*y**a/gam

print('max abs off-diagonal row sum in correlation matrix',float(max(sum(abs(v/S[i]/S[j]) for j,v in enumerate(row) if i!=j) for i,row in enumerate(V))))
m,var,Q,w,k=audit(V,X)
f=Fraction(k,10)
print('expanded u,Q,R',float(decimal(var).sqrt()*decimal(f)),float(Q/f**2),math.sqrt(Q/(nu*f**2)))
print('nominal p, expanded p',tail(Q),tail(Q/f**2))
t=D(0)
for j in range(40):
    mu,vu,q,wf,slope=scatter(t)
    if abs(q-nu)<D('1e-58'): break
    t-=(q-nu)/slope
    assert t>0
assert j<39
print('Newton steps, tau, mu, u, Q, derivative in variance',j,t.sqrt(),mu,vu.sqrt(),q,slope)
print('Q at JSON tau',scatter(D('962.0557535009552')**2)[2])
print('Q neighboring',*[scatter((t.sqrt()+D(delta))**2)[2] for delta in ('-0.0001','0.0001')])
print('floor weights',*[float(v) for v in wf])
zf=[(decimal(v)-mu)/(decimal(s)**2+t).sqrt() for v,s in zip(X,S)]
print('floor extreme row and z',max(enumerate(zf,1),key=lambda pair:abs(pair[1])))
print('shift from scaled model and uncertainty ratio',float(mu-decimal(m)),float(vu.sqrt()/(decimal(var).sqrt()*decimal(f))))
print('Supplied-data diagnostic retaining just the diagonal')
_,_,qdiag,_,kdiag=audit([[v if i==j else Fraction(0) for j,v in enumerate(row)] for i,row in enumerate(V)],X)


print('p at 15 and diagonal grid p',tail(Fraction(15)),tail(qdiag*100/kdiag**2))
print('shift in units of nominal and expanded u',float((decimal(m)-mu)/decimal(var).sqrt()),float((decimal(m)-mu)/(decimal(var).sqrt()*decimal(f))))
print('Correlation row 6 elimination pivot',1-0.068**2/(1-0.134**2))
for i,j,_ in data['links']:
    A=[row[:] for row in V]
    A[i-1][j-1]=A[j-1][i-1]=Fraction(0)
    mr,_,_,_,_=contrast(A,X)
    zmax=max(abs((xi-mr)/si) for xi,si in zip(X,S))
    print('one-link omission',i,j,'max z',float(zmax),'k',max(10, math.ceil(5*zmax)))
    if i==8:
        keep=[r for r in range(n) if r!=i-1]
        mr,ur,*_=contrast([[A[j][k] for k in keep] for j in keep],[X[r] for r in keep])
        print('row 8 score without this link',float(X[i-1]-mr)/math.sqrt(S[i-1]**2+ur))

def unique_keys(pairs):
    assert len(dict(pairs))==len(pairs)
    return dict(pairs)

sizes={'fit':2,'weights':n,'residuals':n,'shift':n,'score':n,'expanded':4,'floor':3}
for idx in range(1,16):
    path=Path(__file__).resolve().parent.parent/'B'/('record%02d'%idx)/'final.json'
    raw=path.read_bytes()
    assert len(raw)<=32768
    obj=json.loads(raw.decode('utf-8'),object_pairs_hook=unique_keys,parse_float=D)
    assert set(obj)==set(sizes)|{'tenths'} and type(obj['tenths']) is int
    for key, size in sizes.items():
        a=obj[key]
        assert type(a) is list and len(a)==size
        assert all(type(v) in [D,int] and decimal(v).is_finite() for v in a)
    if idx in (1,6,15):
        ww=obj['weights']
        uu=obj['fit'][1]
        chk=max(abs(dot(list(map(decimal,row)),ww)-uu**2) for row in V)
        ff=list(map(float,ww))
        bchk=max(abs(math.fsum(float(t)*v for t,v in zip(row,ff))-float(uu)**2) for row in V)
        print('printed weights, record',idx,'decimal sum offset',sum(ww)-1,'decimal Vw error',chk,'float Vw error',bchk,'float sum offset',math.fsum(ff)-1)
print('15 strict saved numeric JSON objects, complete field shapes')
# Supplemental quadrature checks, using independently computed Q, transformed variable, fsum.
q0=float(Q/f**2)
target=float(tail(Q/f**2))
def simpson(fn,start,end,n):
    dx=(end-start)/n
    return dx/3*math.fsum((1 if k in (0,n) else 4 if k%2 else 2)*fn(start+k*dx) for k in range(n+1))
def chi(x):
    return math.sqrt(2/math.pi)*x**14*math.exp(-0.5*x*x)/math.prod(range(1,14,2))
def chi2(x):
    return x**6.5*math.exp(-0.5*x)/(2**7.5*math.gamma(7.5))
for end,panels in [(30,8192),(30,32768),(26,16384),(25,32768),(24,8192),(25,8192),(25,16384),(math.sqrt(q0)+20,16384),(30*math.sqrt(2),50000)]:
    sc=simpson(chi,math.sqrt(q0),end,panels)
    print('chi upper end, panels, sf, error, ratio error',end,panels,sc,sc-target,sc/simpson(chi,0,end,panels)-target)
for dx,panels in [(200,120000),(200,20000),(300,38400),(160,16384)]:
    sc=simpson(chi2,q0,q0+dx,panels)
    print('chi2 interval, panels, sf, error',dx,panels,sc,sc-target)
print('cpu seconds',time.process_time()-started)
