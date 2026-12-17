"""Integer interval certificate. Python 3, standard library only. Run with assertions."""
from fractions import Fraction as Rat
assert __debug__
U=10**68
def ceil(a,b):
    return -((-a)//b)
class I:
    def __init__(self,x,hi=None):
        if hi is None:
            if isinstance(x,I):
                self.a,self.b=x.a,x.b
            else:
                y=Rat(x)*U
                self.a,self.b=y.numerator//y.denominator,ceil(y.numerator,y.denominator)
        else:
            self.a,self.b=x,hi
        assert self.a<=self.b
    def __neg__(self):
        return I(-self.b,-self.a)
    def __add__(self,y):
        y=I(y)
        return I(self.a+y.a,self.b+y.b)
    __radd__=__add__
    def __sub__(self,y):
        return self+-I(y)
    def __rsub__(self,y):
        return I(y)+-self
    def __mul__(self,y):
        y=I(y)
        c=[x*z for x in (self.a,self.b) for z in (y.a,y.b)]
        return I(min(c)//U,ceil(max(c),U))
    __rmul__=__mul__
    def __truediv__(self,y):
        y=I(y)
        if y.b<0:
            return -self/-y
        assert y.a>0
        c=[(x*U,z) for x in (self.a,self.b) for z in (y.a,y.b)]
        return I(min(x//z for x,z in c),max(ceil(x,z) for x,z in c))
    def __abs__(self):
        if self.b<0:
            return -self
        return I(max(0,self.a),max(-self.a,self.b))
    def bounds(self,n=15):
        unit=U//10**n
        def fmt(k):
            return ('-' if k<0 else '')+str(abs(k)//10**n)+'.'+str(abs(k)%10**n).zfill(n)
        return '['+fmt(self.a//unit)+','+fmt(ceil(self.b,unit))+']'
    def __repr__(self):
        return self.bounds(30)
def imin(v):
    return I(min(x.a for x in v),min(x.b for x in v))
def imax(v):
    return I(max(x.a for x in v),max(x.b for x in v))
def weight(x):
    """exp(-x) at exact x >=0 by Taylor's theorem on the negative real axis."""
    x=Rat(x)
    assert 0<=x<=200
    # Work on [-1,0], then square eight times.
    x/=256
    s=y=Rat(1)
    for k in range(1,61):
        y*=-x/k
        s+=y
    out=I(I(s-y*x/61).a,I(s).b)
    for _ in range(8):
        out=out*out
    assert out.a>0
    return out
def cross(v,w):
    return [v[(i+1)%3]*w[(i+2)%3]-v[(i+2)%3]*w[(i+1)%3] for i in range(3)]
def dot(v,w):
    assert len(v)==len(w)
    return sum(x*y for x,y in zip(v,w))
def verify(name,q,wh,wc,d,splits,mb,gb):
    print('\n',name)
    assert len(q)==len(wh)==len(wc)==4 and len(d)==6
    assert all(q[i].a>q[i+1].b for i in range(3)) and q[-1].a>0
    D=[[I(0) for j in range(4)] for i in range(4)]
    ds=iter(d)
    for i in range(4):
        for j in range(i+1,4):
            D[i][j]=D[j][i]=t=I(next(ds))
            assert t.a>0
    # Original rates for all four tests
    a=[[q[i]*D[i][j] for j in range(4)] for i in range(4)]
    margins=[]
    for i,j,k in [(0,1,2),(0,1,3),(0,2,3),(1,2,3)]:
        A,B,C=a[i][j],a[i][k],a[j][k]
        z=q[j]/q[i]
        K=(B+C)/(A*(1+z))
        den=imax([A,B,C])
        low=(C-B*z)/den
        high=(A*(1-z)-B*(1+q[k]/(q[i]*2))+C*(1+q[k]/(q[j]*2)))/den
        assert (K.a>U or K.b<U) and low.a>0 and high.a>0
        margins.append(low if K.b<U else high)
        print(i+1,j+1,k+1,'K',K,'low',low,'high',high,'applied',margins[-1])
    m=imin(margins)
    assert m.a>I(mb).b
    # L = -M transpose, then quotient by constants
    L=[[sum(row[i] for row in a) if j==i else -a[j][i] for j in range(4)] for i in range(4)]
    P=[[L[i][j]-L[3][j] for j in range(3)] for i in range(3)]
    def rows(t):
        return [[P[i][j]-t if i==j else P[i][j] for j in range(3)] for i in range(3)]
    def det(t):
        r,s,u=rows(I(t))
        return dot(r,cross(s,u))
    lo,hi,mid=map(Rat,['0']+list(splits))
    assert lo<hi<mid and det(lo).a>0 and det(hi).b<0 and det(mid).a>0
    print('det at 0,',hi,',',mid,':',det(lo),det(hi),det(mid))
    for _ in range(164):
        t=(lo+hi)/2
        dt=det(t)
        if dt.a>0: lo=t
        elif dt.b<0: hi=t
        else: raise ValueError('increase precision')
    lam=I(I(lo).a,I(hi).b)
    B=rows(lam)
    g=max([cross(B[i],B[(i+1)%3]) for i in range(3)],key=lambda x:max(abs(y).a for y in x))
    assert max(abs(y).a for y in g)>0
    g+=[I(0)]
    mean=dot(q,g)/sum(q)
    f=[(u-mean)/(g[0]-mean) for u in g]
    bh=dot(f,wh)/sum(wh)
    bc=dot(f,wc)/sum(wc)
    G=1-abs(bh)/abs(bc)
    print('lambda',lam,'f',f)
    print('b(h)',bh,'b(c)',bc)
    print('m',m.bounds(32),'G',G.bounds(32))
    assert G.a>I(gb).b
def rational_control():
    n=[0,1,13,150]
    q,wh,wc=[[I(Rat(r)**k) for k in n] for r in ('19/21','499/500','179/180')]
    assert Rat('19/21')<Rat('179/180')<Rat('499/500')<1
    verify('Supplied control',q,wh,wc,'0.01646 2.504 2.648 29.12 2.928 3.044'.split(),['3','10'],'.001023','.0120')
def trial(name,x,h,c,d,splits,m,G):
    x=list(map(Rat,x.split()))
    h,c=Rat(h),Rat(c)
    assert 0<h<c<1 and x[0]==0 and (x[-1]<=6 or h>=Rat('.10') or name=='Boundary')
    q,wh,wc=[[weight(t*e) for e in x] for t in [Rat(1),h,c]]
    print('x',x,'h',h,'c',c,'d',d)
    verify(name,q,wh,wc,d.split(),splits,m,G)
if __name__=='__main__':
    rational_control()
    h,c,eps='.098991578','.09899157811','0.0000000000001'
    a=Rat(eps)**2
    s=1/(Rat(h)*(1-Rat(h)))
    trial('Boundary',f'0 {a} {eps} {s}',h,c,f'3/7 1 1 3/2 {1+a} {1+2*a}',
          ['2.5','3.5'],'4.28578e-27','8.03510e-20')
    trial('Compact A','0 0.000000000001 .22461318 6','.0000000001','.0539376',
          '0.0000000001 .990042202 1 2.1999721 1.00099976071 1.00375377033',
          ['2','3.5'],'.001000000027780','.009616530780479')
    trial('Compact B','0 0.000000000001 .21938645 6','.0000000001','.0543902',
          '0.0000000001 .990323851 1 2.1990003 1.00094972520 1.00355124560',
          ['2','3.5'],'.000950000026737','.009787049850509')
