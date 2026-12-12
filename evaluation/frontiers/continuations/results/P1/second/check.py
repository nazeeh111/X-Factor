"""Independent checks of P1 scalar margins and point witnesses. No submitted code is run."""
from decimal import Decimal as D, getcontext
from fractions import Fraction as R

getcontext().prec = 78
def bounds(lo, hi):
    return I(lo.next_minus(), hi.next_plus())

class I:
    """Outward decimal bounds, enlarging every rounded operation a neighbor."""
    def __init__(self, lo, hi=None):
        self.lo = D(lo)
        self.hi = D(hi) if hi is not None else D(lo)
        assert self.lo.is_finite() and self.hi.is_finite() and self.lo <= self.hi
    def __add__(self, other):
        other = box(other)
        return bounds(self.lo+other.lo,self.hi+other.hi)
    __radd__ = __add__
    def __neg__(self):
        return I(self.hi.copy_negate(), self.lo.copy_negate())
    def __sub__(self, other):
        return self + (-box(other))
    def __rsub__(self, other):
        return box(other) - self
    def __mul__(self, other):
        other = box(other)
        products = [x*y for x in (self.lo,self.hi) for y in (other.lo,other.hi)]
        return bounds(min(products),max(products))
    __rmul__ = __mul__
    def __truediv__(self, other):
        other = box(other)
        assert other.lo > 0
        return self * bounds(1/other.hi,1/other.lo)
    def __rtruediv__(self, other):
        return box(other) / self
    def exp(self):
        return bounds(self.lo.exp(),self.hi.exp())
    def sqrt(self):
        assert self.lo > 0
        return bounds(self.lo.sqrt(),self.hi.sqrt())
    def log(self):
        assert self.lo > 0
        return bounds(self.lo.ln(),self.hi.ln())
    def power(self,q):
        return (self.log()*q).exp()

def box(x):
    return x if isinstance(x,I) else I(x)

def verify(label,b23,r,qs,mode):
    # Physical input uses the upper energy face and shared bath.
    E=[I('0'),I('.15'),I('1.015')]
    B=[[0,'2.5','1.015'],['2.5',0,b23],['1.015',b23,0]]
    T=I('9.5')
    def gibbs(t):
        weights = [(-e/t).exp() for e in E]
        return [w/sum(weights) for w in weights]
    pi = gibbs(T)
    # Row generator. The two nonzero eigenvalues are -s,-f.
    G = [[((E[i]-I(B[i][j]))/T).exp() if i!=j else I(0)
          for j in range(3)] for i in range(3)]
    for i in range(3):
        G[i][i] = -sum(G[i])
    tr = sum(G[i][i] for i in range(3))
    tr2 = sum(G[i][j]*G[j][i] for i in range(3) for j in range(3))
    delta = (2*tr2-tr*tr).sqrt()
    tau = -I(r).log()/delta
    u = 2*tau
    assert 0 < u.lo <= u.hi < 3
    # Uniformization at rate 2. Each off-diagonal rate is at most 1.
    # Every step is stochastic and every component is bounded above by 1.
    P = [[G[i][j]/2+int(i==j) for j in range(3)] for i in range(3)]
    def evolve(t):
        state = gibbs(I(t))
        factor = (-u).exp()
        result = [I(0)] * 3
        for k in range(85):
            result = [v+factor*w for v,w in zip(result,state)]
            state = [sum(state[i]*P[i][j] for i in range(3)) for j in range(3)]
            factor = factor*u/(k+1)
        tail = factor/(1-I(3)/86)
        return [(v+I(0,tail.hi))/p for v,p in zip(result,pi)]
    cold, warm = evolve('.25'),evolve('.775')
    for q0, sign in qs:
        q=I(q0)
        value=sum(p*(c.power(q)-h.power(q)) for p,c,h in zip(pi,cold,warm))
        if mode=='normalized':
            value=value/warm[1].power(q)
        if mode=='F':
            value=value/(q*(q-1))
        assert (value*sign).lo > 0 and value.hi-value.lo < D('1e-51')
        print(f'{label:5}  r={r:9} tau~{tau.lo:.16f} q={str(q0):10} {mode:10} ~{value.lo:.19g}')

def scalar_checks():
    a,b,l,m = map(R,['1.45','1.366','1.016','1.113'])
    for e,z in [('.15',l),('1.015',m)]:
        t = R(e)/R('9.5')
        assert 1+t+t*t/2/(1-t/3)<z
    # 15. Rational slope strips and the ratio after reweighting at q=3.
    for s,t,y,claim in [('1','1.2','-.235','.18'),('1.2','1.3','-.1','.25'),('1.3','1.366','0','.32')]:
        s,t,y,claim=map(R,[s,t,y,claim])
        r = s/b*(a-b)/(a-s)
        assert -R('.35')+R('.85')*r>y
        ratio=(1+y)/(1+l*(1-y))*(R('1.345')+R('.655')*y)/(R('1.345')+R('.655')*l*(1-y))
        assert ratio>claim>(t-1)/t
    # 09 and 01. Projective elimination and the squared ratio.
    for u,v,y in [('1','1.16','-.15'),('1.16','1.24','-.03'),('1.24','1.366','.09')]:
        u,v,y=map(R,[u,v,y])
        assert -R('.35')+R('.85')*(u+R('.35'))/(R('.85')+R('.866')*(a-u)/(a-b))>y
        assert ((1+y)/(1+l*(1-y)))**2>(v-1)/v
    # 03. The upper and lower strips.
    assert R('.33')*3*R('.219')*R('.765')*(l*R('1.35')+R('.35'))<R('.287')
    assert (1-1/a)*R('.713') > R('.2')
    assert R('1.25')/2/b*(a-b)/(a-R('1.25'))>R('.192')
    assert R('.713')*R('.842')/(1+l*R('1.158'))>1-1/b
    # 16. The slow projection and rate comparison.
    assert -R('.854')*R('1.96')+R('.48')*(R('1.48')+m)+R('1.48')*R('.447')*(m-R('.48'))<0
    assert R(5,6)*(R(1,3)-R(13,113))*(l*R('1.324')+R('.324'))*3<R('.93')
    assert R(48,148)*(1-R('.93')*R('.172'))>1-1/b
    # 08. Upper bounds on the gap and scalar 13-order test.
    for i in range(854,956):
        x=R(i,1000)
        gap2=(R('.64')*(1+m))**2-4*(R('1.047')-(x+R('.001'))*l)*(x-R('.446')*m)
        assert (2*x+R('1.36')*R('2.047'))**2>R('3.5')**2*gap2
    for constants in [('1.25','.54','.69','.05'),('1.366','.60','.665','.129')]:
        bv,bn,bs,bi=map(R,constants)
        root=0
        margins=[]
        for i in range(500):
            lo,hi=R(i,500),R(i+1,500)
            while root**4*500<(i+1)*10**12:
                root+=1
            v=R('1.49')*hi*bv/(R('1.49')-bv+hi*bv)
            d=hi*R(root,1000)*(bs*(1-lo)-bi*lo)
            if v<=1 or d<=0:
                continue
            z=-R('.32')+R('2.32')*lo*(bn+R('.32'))/(2-bn+lo*(bn+R('.32')))
            alpha=(1+z)/(1+(1-z)*l)
            y=max(0,1-d/(1-alpha))
            margins.append(((1-d)**12-y**12)/(1-y**12)-(1-1/v))
        assert min(margins)>0
        print('08 order 13, z_V bound',bv,'checked cells',len(margins),'minimum margin ~',float(min(margins)))
    print('Rational comparisons passed')

if __name__=='__main__':
    scalar_checks()
    posneg=[(208,1),(209,-1)]
    verify('15','10.2','.3107',posneg,'F')
    verify('09/01','10.2','.3107',posneg,'raw')
    verify('08','10.21','.3109',posneg,'raw')
    verify('03','10.212','.31083',posneg,'normalized')
    verify('16','10.2','.311',posneg,'normalized')
    verify('01*','10.21154','.3108259',[('208.564336',1),('208.564337',-1)],'raw')
    verify('04','10.213','.31084',[(208,1),('208.57',-1)],'F')
    verify('10','10.21','.31083',[(208,1),('208.565',-1),(209,-1)],'raw')
    verify('13','10.21','.3109',[('208.56',1),('208.57',-1)],'F')
