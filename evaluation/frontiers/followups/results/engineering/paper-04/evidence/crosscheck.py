"""Additional checks using Legendre recurrences and integer leading minors."""
from fractions import Fraction as F
from math import gcd
import solve


def times_x(p):
    # x P_n from the three-term recurrence
    q = [F(0)]*(len(p)+1)
    for n, c in enumerate(p):
        q[n] += c/2
        q[n+1] += c*(n+1)/(4*n+2)
        if n:
            q[n-1] += c*n/(4*n+2)
    return q


def primitive(p):
    q = [F(0)]*(len(p)+1)
    for n, c in enumerate(p):
        q[n+1] += c/(4*n+2)
        if n:
            q[n-1] -= c/(4*n+2)
        else:
            q[0] += c/2
    return q


def times_weight(p, pol):
    # Horner evaluation. Each polynomial 'pol' is in ascending powers of x.
    q = [F(0)]*len(p)
    for c in reversed(pol):
        q = times_x(q)
        for k, z in enumerate(p):
            q[k] += c*z
    return q


def dot(p, q):
    return sum(x*y/(2*i+1) for i, (x, y) in enumerate(zip(p, q)))


def parts(size, taper, hub, ratio):
    # T by integrating the product (hub+x)(1-taper*x)
    a = [F(1), -taper]
    t = [F(0), -hub, (hub*taper-1)/2, taper/3]
    t[0] -= sum(t)
    P = [[F(0)]*i + [F(1)] for i in range(size)]
    aP = [times_weight(p,a) for p in P]
    aaP = [times_weight(p,a) for p in aP]
    J = [primitive(p) for p in P]
    JJ = [primitive(p) for p in J]
    tJ = [times_weight(p,t) for p in J]
    aJJ = [times_weight(p,a) for p in JJ]
    A = [[dot(x,y) for y in aP] for x in aaP]
    B = [[dot(x,y)-ratio**2*dot(xx,yy) for y,yy in zip(J,JJ)] for x,xx in zip(tJ,aJJ)]
    return A, B, P


def signs(A, B, speed):
    # Integer Bareiss elimination. A common positive scale preserves signs.
    mat = [[x+speed**2*y for x,y in zip(a,b)] for a,b in zip(A,B)]
    d = 1
    for row in mat:
        for x in row:
            d = d*x.denominator//gcd(d,x.denominator)
    G = [[x.numerator*(d//x.denominator) for x in row] for row in mat]
    n = len(G)
    previous = 1
    negative = []
    for k in range(n):
        minor = G[k][k]
        if not minor:
            raise ArithmeticError("zero leading minor")
        if minor*previous < 0:
            negative.append(k+1)
        for i in range(k+1,n):
            for j in range(k+1,n):
                G[i][j], rem = divmod(minor*G[i][j]-G[i][k]*G[k][j], previous)
                if rem:
                    raise ArithmeticError("nonexact division")
        previous = minor
    return tuple(negative)


def main():
    # A clamped displacement polynomial of degree <=15 has curvature degree <=13.
    A,B,_ = parts(14, F(1,2), F(0), 3)
    old = signs(A,B,11)
    if len(old) != 2:
        raise ValueError("background example")
    print("Background polynomial example at 11, negative pivots", old)

    A,B,P = parts(21, F(3,5), F(1,8), 4)
    projected = [times_weight(p,[F(3,4),-F(3,5)])[:20] for p in P]
    for i in range(16,21):
        for j in range(16,21):
            A[i][j] = F(3,2)*dot(projected[i],projected[j])+dot(P[i],P[j])/50
            B[i][j] = F(0)
    if (A,B) != solve.form_parts():
        raise ValueError("matrix mismatch")
    for label, expected in solve.cases:
        if signs(A,B,F(label)) != expected:
            raise ValueError(label)
    print("Both rational matrices and all five pivot patterns agree.")

    # A valid but insufficient constant-only tail estimate.
    for i in range(16,21):
        for j in range(16,21):
            A[i][j] = (F(8,125)-F(6400,919677))*dot(P[i],P[j])
    loose = signs(A,B,F(20))
    if loose != (1,2,17):
        raise ValueError("coarse estimate")
    print("Constant-only lower form at 20, negative pivots", loose)


if __name__ == "__main__":
    main()
