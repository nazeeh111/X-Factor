"""Reproduce bounds with integer arithmetic. Python 3, no packages. Run without -O."""
from fractions import Fraction as F
from itertools import combinations

P = 80
S = 10**P
def interval(x):
    if isinstance(x,I):
        return x
    f = F(x)*S
    return I(f.numerator//f.denominator,-((-f.numerator)//f.denominator))

class I:
    """Closed intervals in units of 10**(-P), rounded outwards."""
    def __init__(self,l,u):
        assert type(l) is int and type(u) is int and l<=u
        self.l,self.u=l,u
    def __neg__(x): return I(-x.u,-x.l)
    def __abs__(x):
        if x.l>=0: return x
        if x.u<=0: return -x
        return I(0,max(-x.l,x.u))
    def __add__(x,b):
        y=interval(b)
        return I(x.l+y.l,x.u+y.u)
    __radd__=__add__
    def __sub__(x,b): return x+(-interval(b))
    def __rsub__(x,b): return interval(b)+(-x)
    def __mul__(x,b):
        y=interval(b)
        w=[a*c for a in (x.l,x.u) for c in (y.l,y.u)]
        return I(min(w)//S,-((-max(w))//S))
    __rmul__=__mul__
    def __truediv__(x,b):
        y=interval(b)
        if y.u<0: return (-x)/(-y)
        assert y.l>0
        return x*I((S*S)//y.u,-((-S*S)//y.l))
    def __rtruediv__(x,b): return interval(b)/x
    def __gt__(x,b): return x.l>interval(b).u
    def __lt__(x,b): return x.u<interval(b).l
    def __str__(x):
        k=36
        def dec(n):
            a,b=divmod(abs(n),10**k)
            return ('-' if n<0 else '')+str(a)+'.'+str(b).zfill(k)
        U=10**(P-k)
        return '['+dec(x.l//U)+','+dec(-((-x.u)//U))+']'
def maximum(*xs): return I(max(x.l for x in xs),max(x.u for x in xs))
def minimum(*xs): return I(min(x.l for x in xs),min(x.u for x in xs))

def decay(t):
    # Enclose exp(-t) by consecutive Taylor sums on -t/64, then square.
    if t==0: return interval(1)
    z=interval(t)/64
    assert z>0 and z<1
    a=b=interval(1)
    for i in range(1,52):
        b=-b*z/i
        c=a+b
        if i==51:
            y=I(c.l,a.u)
        a=c
    for i in range(6): y=y*y
    return y

def dot(x,y): return sum(a*b for a,b in zip(x,y))
def cross(x,y): return [x[i-2]*y[i-1]-x[i-1]*y[i-2] for i in range(3)]
def eigen(q,d):
    # L = -M^T, B its representation mod constants
    L=[[-q[j]*d[i][j] for j in range(4)] for i in range(4)]
    for i in range(4): L[i][i]=-sum(L[i])
    B=[[L[i][j]-L[0][j] for j in range(1,4)] for i in range(1,4)]
    tr=sum(B[i][i] for i in range(3))
    def shift(t):
        return [[B[i][j]-(t if i==j else 0) for j in range(3)] for i in range(3)]
    def p(t):
        a,b,c=shift(t)
        return dot(a,cross(b,c))
    u=0
    v=S//10000
    while p(I(v,v))>0:
        u=v
        v=v*21//20
        assert v<tr.l
    for _ in range(180):
        r=(u+v)//2
        value=p(I(r,r))
        if value>0: u=r
        elif value<0: v=r
        else: break
    assert p(0)>0 and p(I(u,u))>0 and p(I(v,v))<0 and tr>3*I(v,v)
    root=I(u,v)
    assert u>0 and v-u<10**(P-45)
    print('lambda',root)
    rows=shift(root)
    # Construct g = (f_2-f_1, f_3-f_1, f_4-f_1) up to scale
    g=max((cross(a,b) for a,b in combinations(rows,2)), key=lambda x:dot(x,x).l)
    assert dot(g,g)>0
    start=-dot(q[1:],g)/sum(q)
    f=[interval(1)]+[(x+start)/start for x in g]
    print('f',*f)
    assert abs(dot(q,f)).u<=10**(P-38)
    for x,row in zip(f,L):
        assert abs(dot(f,row)-root*x).u<=10**(P-38)
    return f

def verify(name,q,hot,cold,conductances,m0,G0):
    print('\n'+name)
    assert all(q[i]>q[i+1] for i in range(3)) and q[-1]>0
    d=[[interval(0) for j in range(4)] for i in range(4)]
    assert len(conductances)==6
    for (i,j),x in zip(combinations(range(4),2),conductances):
        d[i][j]=d[j][i]=interval(x)
        assert d[i][j]>0
    f=eigen(q,d)
    bh,bc=[dot(f,w)/sum(w) for w in (hot,cold)]
    G=1-abs(bh)/abs(bc)
    print('b(h)',bh,'b(c)',bc)
    margins=[]
    for i,j,k in combinations(range(4),3):
        a,b,e=q[i]*d[i][j],q[i]*d[i][k],q[j]*d[j][k]
        z=q[j]/q[i]
        K=(b+e)/(a*(1+z))
        plus=a*(1-z)-b*(1+q[k]/(2*q[i]))+e*(1+q[k]/(2*q[j]))
        minus=e-b*z
        top=maximum(a,b,e)
        print('%d%d%d'%(i+1,j+1,k+1),'K',K,'R+/max',plus/top,'R-/max',minus/top)
        assert K>1 or K<1
        assert plus>0 and minus>0
        margins.append((plus if K>1 else minus)/top)
    m=minimum(*margins)
    print('m',m,'G',G)
    assert m>m0 and G>G0
    return f
def direct(name,X,h,c,d,m0,G0):
    X=[F(x) for x in X.split()]
    h,c=F(h),F(c)
    assert X[0]==0 and len(X)==4 and 0<h<c<1
    if name.startswith("Compact"): assert X[-1]<=6
    def weights(t):return [decay(t*x) for x in X]
    return verify(name,weights(1),weights(h),weights(c),d.split(),m0,G0)

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable assertions')
    n=[0,1,13,150]
    def powers(a,b): return [interval(F(a,b)**k) for k in n]
    verify('Baseline',powers(19,21),powers(499,500),powers(179,180),
           '.01646 2.504 2.648 29.12 2.928 3.044'.split(),'.001023','.012')
    direct('Compact A','0 .0000062 .225 6','.000001','.0539',
           '.000001 .99002 1 2.203 1.001007 1.003768','.001','.0095')
    direct('Compact B','0 .0000000001 .225 6','.000000001','.0539',
           '.00000001 .990058855934 1 2.2 1.000999760981 1.003754871508',
           '.00100000019967','.00961651543464')
    direct('Compact C','0 .0000000001 .225 6','.000000001','.0539',
           '.00000001 .989859952163 1 2.2 1.001019776586 1.003829989311',
           '.00102000019951','.00954953853827')
    direct('Compact D','0 .0000000001 .221 6','.000000001','.0541',
           '.00000001 .990388404834 1 2.2 1.000949725472 1.003556631991',
           '.00095000019965','.00978661390527')
    direct('Larger span E','0 .0000000001 .234 15','.057','.088',
           '.00000001 .990451628435 1 2.2 1.001001001148 1.003781019587',
           '.00100000019975','.01010334396138')
    for label,L,h,c,G0 in [
        ('Near gain limit F','14.09584','.0630019','.09674615','.01000000221842'),
        ('Near hot limit G','11.211737','.09899','.0989915781','1.549455e-11')]:
        direct(label,'0 1e-22 1e-11 '+L,h,c,
               '.5 1 1 2 1.0000000000000000000002 1.0000000000000000000003',
               '4.99999999e-23',G0)
