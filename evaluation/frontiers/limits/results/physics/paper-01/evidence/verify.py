"""Validate a simple slow left mode by exact rational inertia and elimination.
Run in any fresh directory with Python >=3.8, no third-party packages."""
from fractions import Fraction as F
from itertools import combinations

def num(x):
    return f'{float(x):.14g}'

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

# Tight elementary bound on exp(-x) for the small chosen energies
def expm(x):
    assert 0 <= x <= 6
    term=F(1)
    acc=term
    for k in range(1,74):
        term*=-x/k
        acc+=term
    assert term<=0
    den=2**128
    return F(acc*den//1,den),F((acc-term*x/74)*den//1+1,den)

def validate(x,h,c,ds,mg,gg):
    print('energies',*[num(z) for z in x], 'h',num(h),'c',num(c))
    assert x[0]==0<x[1]<x[2]<x[3]<=6 and 0<h<c<1
    q=[expm(z) for z in x]
    d=[[F(0) for j in x] for i in x]
    for (i,j),v in zip(combinations(range(4),2),ds):
        assert v>0
        d[i][j]=d[j][i]=v
    mins=[]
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
        sel=[mhi] if diff[0]>0 else [mlo] if diff[1]<0 else [mlo,mhi]
        assert all(t[0]>=mg for t in sel)
        mins.append(min(t[0] for t in sel))
        print('triple',i+1,j+1,k+1,'K sign from (b+d-a(1+z))/q_i',num(diff[0]),num(diff[1]),'low, high margins',num(mlo[0]),num(mhi[0]))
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
    for i in range(62):
        mid=(left+right)/2
        if solve(one(mid))<=1:left=mid
        else:right=mid
    assert left>0 and solve(one(left))==1 and solve(one(right))==2
    show('lambda',left,right)
    f=solve((left,right),True)
    for i,v in enumerate(f):
        show(f'f{i+1}',*v)
    def minus_b(t):
        w=[expm(t*v) for v in x]
        return div(scale(-1,add(*(mul(p,y) for p,y in zip(w,f)))),add(*w))
    H=minus_b(h)
    C=minus_b(c)
    assert H[0]>0 and C[0]>0
    G=sub(one(F(1)),div(H,C))
    show('-b(h)',*H)
    show('-b(c)',*C)
    show('G',*G)
    assert G[0]>=gg
    print('proved bounds m >=',mg,'G >=',gg)
if __name__=='__main__':
    validate(list(map(F,('0','0.0000001','0.222','6'))),F('0.000001'),F('0.054'),
             list(map(F,('0.000001','1','1.01','2.22','1.011012','1.013789'))),
             F('0.00100186585097'),F('0.00960802651367'))
