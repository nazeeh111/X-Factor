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
    return L,min(U,H)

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

def drift(y,Y,r,R,a,b,kind):
    """Return downward bounds for D and rho in one box."""
    n=min(diff(r,b),diff(R,b))
    z=ex(U*y)[1]
    u=ex(U*r)[1]
    if kind=='R':
        p=up((2*U+u)*phi(y,b),U)
        rho=237*U//1000
    else:
        # e^{-by}-e^{-y} = phi_y(b) (1-e^{-y})
        p=up((U-ex(U*Y)[0])*phi(y,b),U)
        u0=ex(U*R)[0]
        t=U+z
        q=t+u
        # Lower bounds for (1-z)/(6(1-u)) and u/[2T(z+(2+Q/2)u)]
        small=max(0,U-z)*U//(6*(U-u0)) if u0<U else 0
        large=u0*U**3//(t*(2*z*U+(4*U+q)*u0))
        rho=min(small,large)
    w=n*U//(n+p) if n+p>0 else 0
    A,B=dr(y,a),dr(r,a)
    assert A<=B and 0<=rho<U
    return A+w*(B-A)//U,rho

def peak(x,X,a,b,d):
    """Upper bound on max (v-d)exp(-tv), v in [x,X], t in [a,b]."""
    if X<=d:
        return up((X-d)*ex(b*X)[0],U)
    if a*(X-d)<=U2:
        p=X
    elif a*(x-d)>=U2:
        p=x
    else:
        return up(ex(U2+a*d)[1]*U,a)
    assert p>d
    return up((p-d)*ex(a*p)[1],U)

def last(r,a,d,rho):
    """Upper bound on max ((1-rho)s-d)exp(-ts) over s>=r, t>=a."""
    alpha=U-rho
    if a*(alpha*r-d*U)>=alpha*U2:
        return up((alpha*r-d*U)*ex(a*r)[1],U2)
    return up(alpha*ex(U2+a*d*U//alpha)[1],a)

def band(a,b,kind):
    assert 0<a<b<U
    todo=[(0,50*U,U//100 if kind=="D" and a<U//10 else 0,50*U)]
    cnt=0
    while todo:
        y,Y,r,R=todo.pop()
        if y>R:
            continue
        r=max(y,r)
        Y=min(R,Y)
        d,rho=drift(y,Y,r,R,a,b,kind)
        if peak(y,Y,a,b,d)+peak(r,R,a,b,d)+last(r,a,d,rho)<d:
            cnt+=1
            continue
        if Y-y>R-r:
            j=(Y+y)//2
            assert y<j<Y,(y,Y,r,R)
            todo.extend([(y,j,r,R),(j,Y,r,R)])
        else:
            j=(R+r)//2
            assert r<j<R,(y,Y,r,R)
            todo.extend([(y,Y,r,j),(y,Y,j,R)])
    return cnt

if __name__=='__main__':
    lower=98991578113852*U//10**15
    upper=98991578113853*U//10**15
    assert ex(up(U**3,U-lower))[0]*(U-lower)>3*lower*U
    assert ex(U**3//(U-upper))[1]*(U-upper)<3*upper*U
    print('Threshold strictly between 0.098991578113852 and 0.098991578113853.')
    endpoints=[lower]+[k*U//100 for k in (10,11,12,13,14,16,20,25,30,40)]
    for kind in ['R','D']:
        for a,b in zip(endpoints,endpoints[1:]):
            print(kind,'in units 10^-15',a*10**15//U,b*10**15//U,'verified boxes',band(a,b,kind),flush=True)
    print('All finite checks passed. The small-r D corner at the threshold is covered analytically.')
