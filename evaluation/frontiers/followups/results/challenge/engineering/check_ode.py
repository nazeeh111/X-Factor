"""Independent continuum test for the clamped beam. Standard library only.

The determinant of the two free-end tractions is one of the minors
of a four-state ODE. This computes that determinant as a polynomial
in t = s^2/400 with a uniform remainder via a residual bound. No input
code, imports from submitted files or floating-point signs are used.
"""
from fractions import Fraction as F
from math import comb
import sys
import time

if not __debug__:
    raise RuntimeError("Run with assertions")
N = 560
W = (1, 4, 30, 1200, 4000)
# w=x/5. In increasing powers of w.
p = (1, -9, 27, -27)          # a^3
a4 = (1, -12, 54, -108, 81)   # a^4
theta = (775, -1250, -23125, 50000)  # 2000*T(5w)
a = (1, -3)
# t can be complex. p >= 8/125, T <= 31/80, |t| <= 101/100.
rho = F(101, 100)
ip = F(125, 8)
q = 155*rho
z = 6400*rho
assert max(4*ip, (2*30 + q)/4, F(1200, 30),
           (4000*ip + z)/1200, (1200*q + 4*z)/4000) < 63


def advance(rows, n):
    """Right side for derivative n+1 at w=0, or residual when truncated.
    Entries are integer polynomials in t. Each row is a minor's
    derivatives in increasing order. Zero entries above the cutoff
    are set by the caller.
    """
    X,Y,Z,U,V = range(5)
    fall = [1]
    for i in range(4):
        fall.append(fall[-1] * (n-i))

    def force(coef, index, fac=1, first=0, der=0, shift=0):
        for i in range(first, min(n+1, len(coef))):
            yield (fac * coef[i] * fall[i], rows[index][n-i+der], shift)

    def poly(*groups):
        terms = [e for group in groups for e in group if e[1]]
        size = max((len(r)+j for b,r,j in terms), default=0)
        out = [0]*size
        for b,r,j in terms:
            for k,v in enumerate(r,j):
                out[k] += b*v
        while out and out[-1] == 0:
            out.pop()
        return out

    def direct(i, fac):
        return ((fac, rows[i][n], 0),)
    return (
        poly(direct(Y,5), force(p,X,-1,first=1,der=1)),
        poly(direct(Z,10), force(theta,X,shift=1)),
        poly(direct(U,5)),
        poly(direct(V,5), force(a4,X,-32000,shift=1),
             force(p,U,-1,first=1,der=1)),
        poly(force(theta,U,shift=1), force(a,Y,-32000,shift=1))
    )


def evaluate(order):
    rows = [[[]], [[]], [[]], [[]], [[1]]]
    den = 1
    total = [1]
    for n in range(order):
        step = advance(rows,n)
        for r,v in zip(rows, step):
            r.append(v)
        # V at w=1/5 accumulated over common denominator (n+1)!5^(n+1)
        factor = 5*(n+1)
        den *= factor
        total = [v*factor for v in total]
        v = step[-1]
        if len(total)<len(v):
            total.extend([0]*(len(v)-len(total)))
        for k,x in enumerate(v):
            total[k] += x
        if n>=4:
            for r in rows:
                r[n-4] = []
    # Residual of the w-equations has degree <= order+4. Divide by
    # 5 to get the x-equations and by p for rows one and four.
    res = [F(0)]*5
    dn = den
    for n in range(order, order+6):
        diff = advance(rows, n)
        if n==order+5:
            assert all(not u for u in diff)
        for i,c in enumerate(diff):
            bound = sum(map(abs,c))*rho**len(c)
            res[i] += bound*(ip if i in (0,3) else 1)/(5*dn*W[i])
        dn *= 5*(n+1)
        for r in rows:
            r.append([])
    error = max(res)*3**63*W[-1]
    return total, den, error


def interval_sign(coeff, den, left, right, sign, err):
    """Bernstein coefficient check by the substitution
    t=(left + right*u)/(1000*(1+u)), u in [0,infinity].
    """
    n = len(coeff)-1
    power = [1]
    q = [sign*coeff[-1]]
    for r in range(1,n+1):
        power = [1000*(a+b) for a,b in zip(power+[0],[0]+power)]
        c = sign*coeff[n-r]
        q = [a*left + b*right + c*p for a,b,p in zip(q+[0],[0]+q,power)]
    # min_k q[k]/power[k]/den bounds the signed polynomial everywhere.
    assert len(q) == n+1
    assert power == [1000**n*comb(n,k) for k in range(n+1)]
    margin = min(F(y,d*den) for y,d in zip(q,power))
    print(f"  [{left}/1000,{right}/1000] sign {sign:+d} margin > {int(margin*10**10)}/10^10")
    assert margin > err


def point_sign(coeff,den,s,sign,err):
    t = F(s)**2/400
    value = 0
    scale = 1
    for a in reversed(coeff):
        value = t.numerator*value + a*scale
        scale *= t.denominator
    y = F(value, den*(scale//t.denominator))
    print(f"  s={s} sign {sign:+d} margin > {int(sign*y*10**22)}/10^22")
    assert sign*y > err
    return t


def main():
    start, wall = time.process_time(), time.perf_counter()
    coeff, den, err = evaluate(N)
    print('Taylor order',N,'determinant degree',len(coeff)-1)
    assert coeff[0] == den
    assert err > 0
    digits = 0
    while err*10**(digits+1) < 1:
        digits += 1
    print('Uniform error in V < 10^(-%d), in dV/dt < 10^(-%d)' % (digits,digits-2))
    assert digits>=27
    grad = [k*x for k,x in enumerate(coeff) if k]
    print("V signs for t=s^2/400")
    for l,h,sign in [(0,2,1),(3,80,-1),(81,1000,1)]:
        interval_sign(coeff,den,l,h,sign,err)
    print("dV/dt signs")
    for l,h,sign in [(2,3,-1),(80,81,1)]:
        interval_sign(grad,den,l,h,sign,100*err)
    print("V at narrowest bracket endpoints")
    for l,r,b,c,d in [
            ("1.03363228240901830", "1.03363228240901831", +1,2,3),
            ("5.68085185424694251", "5.68085185424694252", -1,80,81)]:
        x = point_sign(coeff,den,l, b,err)
        y = point_sign(coeff,den,r,-b,err)
        assert c < x*1000 < y*1000 < d
    print("Two simple determinant zeros, no others through 20.")
    print("Python",sys.version.split()[0],"CPU seconds %.5f elapsed %.5f" %
          (time.process_time()-start,time.perf_counter()-wall))


if __name__=='__main__':
    main()
