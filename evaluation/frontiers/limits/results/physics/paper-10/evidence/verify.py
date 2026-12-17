"""Validate the examples by exact rational inertia and interval elimination.
Use python3 -B -S evidence/verify.py. No third-party packages."""
from fractions import Fraction as F
from itertools import combinations

def num(x):
    return f'{float(x):.15g}'

def show(label,lo,hi):
    assert lo <= hi
    print(label,'[',num(lo),',',num(hi),'] (rounded for display)')

def scale(coeff,I):
    a,b=I
    return (a*coeff,b*coeff) if coeff>=0 else (b*coeff,a*coeff)
def add(*args):
    return tuple(sum(v) for v in zip(*args))
def sub(I,J):
    return add(I,scale(-1,J))
def mul(I,J):
    a=[x*y for x in I for y in J]
    return min(a),max(a)
def div(I,J):
    assert J[0]>0
    return mul(I,(1/J[1],1/J[0]))
def one(x):
    return x,x

def expm(x):
    # Reduce by 32, alternate Taylor terms through 65 and 66, then square.
    assert isinstance(x,F) and 0<=x<=25
    x/=32
    term=F(1)
    acc=term
    for k in range(1,66):
        term*=-x/k
        acc+=term
    assert term<=0
    den=2**256
    def widen(a,b):
        return F(a*den//1,den),F(b*den//1+1,den)
    left,right=widen(acc,acc-term*x/66)
    for _ in range(5):
        assert left>0
        left,right=widen(left**2,right**2)
    return left,right

def validate(name,x,h,c,ds,mg,gg,bits=88):
    print('\nCase',name,'energies',*[num(z) for z in x], 'h',num(h),'c',num(c))
    assert x[0]==0<x[1]<x[2]<x[3] and 0<h<c<1
    q,H,C=([expm(t*z) for z in x] for t in (F(1),h,c))
    validate_weights(q,H,C,ds,mg,gg,bits,2 if name=="C" else 3)

def validate_weights(q,hot,cold,ds,mg,gg,bits,limiter=1):
    assert len(ds)==6 and len(hot)==len(cold)==len(q)==4
    assert all(v[0]>0 for v in q+hot+cold)
    d=[[F(0) for j in q] for i in q]
    for (i,j),v in zip(combinations(range(4),2),ds):
        assert v>0
        d[i][j]=d[j][i]=v
    mins=[]
    upper=[]
    for i,j,k in combinations(range(4),3):
        # both residuals divided by q_i
        z=div(q[j],q[i])
        y=div(q[k],q[i])
        a,b,r=d[i][j],d[i][k],d[j][k]
        diff=add(one(b-a),scale(r-a,z))
        lo=scale(r-b,z)
        hi=add(scale(a-b,sub(one(F(1)),z)),scale(r-b,add(z,scale(F('0.5'),y))))
        denom=tuple(max(a,b,r*t) for t in z)
        mlo=div(lo,denom)
        mhi=div(hi,denom)
        assert mlo[0]>0 and mhi[0]>0
        assert diff[0]>0 or diff[1]<0
        assert (diff[0]>0)==(i==0)
        sel=[mhi] if diff[0]>0 else [mlo] if diff[1]<0 else [mlo,mhi]
        assert all(t[0]>=mg for t in sel)
        mins.append(min(t[0] for t in sel))
        upper.append(min(t[1] for t in sel))
        print('triple',i+1,j+1,k+1,'K sign from (b+d-a(1+z))/q_i',num(diff[0]),num(diff[1]),'low, high margins',num(mlo[0]),num(mhi[0]))
    assert all(upper[limiter]<mins[i] for i in range(4) if i!=limiter)
    print('m >=',num(min(mins)),'(rounded for display)')
    # -M^T - lambda I, eliminate coordinates 2,3,4 then 1.
    # Similar via positive diagonal scaling to a symmetric matrix, with
    # the same scalar pivots and hence inertia given by their signs.
    def solve(L,vector=False):
        mat=[[scale(-d[i][j],q[j]) for j in range(4)] for i in range(4)]
        for i in range(4):
            mat[i][i]=scale(-1,add(L,*mat[i]))
        order=(1,2,3,0)
        neg=0
        for pos,i in enumerate(order):
            if vector and i==0:
                break
            pivot=mat[i][i]
            if pivot[1]<0:
                neg+=1
                sign=-1
            else:
                assert pivot[0]>0
                sign=1
            for j in order[pos+1:]:
                fac=div(scale(sign,mat[j][i]),scale(sign,pivot))
                for k in order[pos+1:]:
                    mat[j][k]=sub(mat[j][k],mul(fac,mat[i][k]))
        if not vector:
            return neg
        f=[one(F(1))]
        ff={0:f[0]}
        for i in reversed(order[:-1]):
            p=mat[i][i]
            s=1 if p[0]>0 else -1
            ff[i]=div(scale(-s,add(*(mul(mat[i][j],v) for j,v in ff.items()))),scale(s,p))
        return [ff[i] for i in range(4)]
    left=F(0)
    right=F(10)
    assert solve(one(right))>=2
    for i in range(bits):
        mid=(left+right)/2
        if solve(one(mid))<=1:left=mid
        else:right=mid
    assert left>0 and solve(one(left))==1 and solve(one(right))==2
    show('lambda',left,right)
    f=solve((left,right),True)
    for i,v in enumerate(f):
        show(f'f{i+1}',*v)
    def contains_zero(x):return x[0]<=0<=x[1]
    assert contains_zero(add(*(mul(v,u) for v,u in zip(q,f))))
    for i in range(4):
        rhs=add(*(scale(d[i][j],mul(q[j],sub(f[i],f[j]))) for j in range(4)))
        assert contains_zero(sub(rhs,mul((left,right),f[i])))
    def minus_b(w):
        return div(scale(-1,add(*(mul(p,y) for p,y in zip(w,f)))),add(*w))
    H=minus_b(hot)
    C=minus_b(cold)
    assert H[0]>0 and C[0]>0
    G=sub(one(F(1)),div(H,C))
    show('-b(h)',*H)
    show('-b(c)',*C)
    show('G',*G)
    assert G[0]>=gg
    print('proved bounds m >=',mg,'G >=',gg)

def prior():
    # Exact unnormalized weights in the supplied rational example
    print('\nControl, supplied example')
    ns=(0,1,13,150)
    q,H,C=([one(t**n) for n in ns] for t in (F(19,21),F(499,500),F(179,180)))
    validate_weights(q,H,C,list(map(F,('0.01646','2.504','2.648','29.12','2.928','3.044'))),
                     F('0.00102316810763'),F('0.01209002022505'),80)

def finite_cases():
    # tuple fields are name, x3, x4, h, c, d14, d23, d24, d34, m floor, G floor
    cases=[
      ('A','0.22461320877','6','1e-10','0.053937605',
       '1.010057953430','2.222099609375','1.011067769678','1.013849479375',
       '0.00100000000991','0.00961653083384'),
      ('B','0.22526409149','6.03898','1e-10','0.054762137',
       '1.010029108437','2.222169799805','1.011038943686','1.013822552464',
       '0.00100000001012','0.01000005104092'),
      ('C','0.27202188492','15.50513458252','0.05729682','0.089036028',
       '1.008344326075','2.226685256958','1.009353679682','1.012276461799',
       '0.00100000000975','0.01000003196324'),
      ('D','0.21287128448','6','1e-10','0.054949462',
       '1.009416596916','2.218484802246','1.010314392088','1.012756494790',
       '0.00088968634852','0.01000015031112')]
    for name,*values in cases:
        y,z,h,c,b,d,j,k,mg,gg=map(F,values)
        if name=='D':
            b,j,k=[1+(v-1)*F('0.99995') for v in (b,j,k)]
        validate(name,[F(0),F('1e-11'),y,z],h,c,
                 [F('1e-10'),F(1),b,d,j,k],mg,gg)

def sharp_cases():
    eps=F('1e-18')
    for name,h,c in [('E','0.09899157811385','0.098991578113851'),
                     ('F','0.07042223501749','0.070422235017495')]:
        h,c=F(h),F(c)
        z=1/(h*(1-h)) if name=='E' else F(6)
        validate(name,[F(0),eps**2,eps,z],h,c,
                 [F('0.5'),F(1),F(1),F(2),1+2*eps**2,1+3*eps**2],
                 F('4.999999999999e-37'),F('1.99616368e-29' if name=='E' else '1.92478461e-28'),188)

if __name__=='__main__':
    finite_cases()
    sharp_cases()
    prior()
