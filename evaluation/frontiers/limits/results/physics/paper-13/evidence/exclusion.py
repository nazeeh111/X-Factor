"""Finite integer proof for log-derivative bounds. Python 3 standard library."""
from functools import lru_cache
assert __debug__
U=10**48
U2=U*U

def up(n,d):
    assert d>0
    return -((-n)//d)

@lru_cache(maxsize=100000)
def ex(n):
    """Return bounds in units 1/U on exp(-n/U^2)."""
    den=128*U2
    assert 0<=n<=den
    lo=hi=L=H=U
    for i in range(1,21):
        lo=lo*n//(i*den)
        hi=up(hi*n,i*den)
        if i%2:
            L-=hi
            H-=lo
        else:
            if i<20: L+=lo
            H+=hi
    # Lower sum stops at degree 19. Upper sum stops at degree 20.
    assert L>=0
    for _ in range(7):
        L=L*L//U
        H=up(H*H,U)
    return L,H

@lru_cache(maxsize=50000)
def dr(x,a):
    """Lower bound for D_x(a)."""
    if not x:
        return U2//(U-a)
    return x*U//(U-ex((U-a)*x)[0])

@lru_cache(maxsize=50000)
def phi(y,b):
    """Upper bound for the weight factor phi_y(b)."""
    if not y:
        return U-b
    z=ex(U*y)[0]
    return up((ex(b*y)[1]-z)*U,U-z)

@lru_cache(maxsize=50000)
def diff(r,b):
    return max(0,ex(b*r)[0]-ex(U*r)[1])

def drift(y,r,R,a,b):
    """Lower envelope of numerator decay on a rectangle."""
    n=min(diff(r,b),diff(R,b))
    p=up((2*U+ex(U*r)[1])*phi(y,b),U)
    w=n*U//(n+p)
    A,B=dr(y,a),dr(r,a)
    assert A<=B
    return A+w*(B-A)//U

def peak(x,X,a,d):
    """Upper bound on max (v-d)exp(-a v), v in [x,X], X=None for infinity."""
    if X is not None and a*(X-d)<=U2:
        p=X
    elif a*(x-d)>=U2:
        p=x
    else:
        return up(ex(U2+a*d)[1]*U,a)
    return up((p-d)*ex(a*p)[int(p>=d)],U)

def band(a,b,l):
    a,b,l=a*U//100,b*U//100,l*U//100
    todo=[(0,50*U,0,50*U)]
    cnt=0
    while todo:
        y,Y,r,R=todo.pop()
        if y>R:
            continue
        r=max(y,r)
        Y=min(R,Y)
        d=drift(y,r,R,a,b)+l
        if peak(y,Y,a,d)+peak(r,R,a,d)+peak(r,None,a,d)<=d:
            cnt+=1
            continue
        if Y-y>R-r:
            j=(Y+y)//2
            assert y<j<Y
            todo.extend([(y,j,r,R),(j,Y,r,R)])
        else:
            j=(R+r)//2
            assert r<j<R
            todo.extend([(y,Y,r,j),(y,Y,j,R)])
    return cnt

if __name__=='__main__':
    bands=[(10,11,32),(11,12,16),(12,13,6),(13,14,0),(14,16,0),(16,20,0),(20,40,0)]
    end=10
    total=0
    for a,b,l in bands:
        assert a==end and b>a and l>=0
        end=b
        total+=(b-a)*l
        print('hundredths',a,b,'L <=',l,'/100 verified boxes',band(a,b,l),flush=True)
    assert end==40 and total<=54
    print('Integrated log-growth bound',total,'/10000')
