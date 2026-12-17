"""Independent continuum verification by a differential equation and exterior minors.

No imports of packet code or floating-point sign tests. See REVIEW.md for proof.
"""
from fractions import Fraction as F
from math import comb
from pathlib import Path
from hashlib import sha256
from datetime import datetime, timezone
from time import monotonic, process_time
import sys

QUESTION = "6122db3786034789680389a99262398c7d7a32d7cb4b19dc10880d7605b5a3e5"
N = 1280
R = F(6,5)
SLOPE, HUB = F(3,5), F(1,8)
MAXSPEED, HARMONIC = 20, 4
S, C = MAXSPEED**2, (HARMONIC*MAXSPEED)**2
T1 = -HUB
T2 = -(1-SLOPE*HUB)/2
T3 = SLOPE/3
T = [-T1-T2-T3, T1, T2, T3]
L = 5


def require(b, note):
    if not b:
        raise ArithmeticError(note)


def strict_int(f):
    f = F(f)
    require(f.denominator == 1, "recurrence scaling")
    return f.numerator


def a_power(k):
    return [comb(k,i)*(-SLOPE)**i for i in range(k+1)]


def majorant():
    # Integrate a coefficientwise norm majorant on [0,R]. Row weights
    # for X,Y,Z,V,D are 1,6,48,768,4608, respectively.
    B = ((1-SLOPE*R)**(-2)-1)/(2*SLOPE)
    Tbar = sum(abs(c)*R**(k+1)/(k+1) for k,c in enumerate(T))
    Abar = R+SLOPE*R**2/2
    scale = [1,6,48,768,4608]
    x,y,z,v,d = map(F,scale)
    bound = (max(y/x,d/v)*B + max(2*z/y,v/z)*R
             + S*max(x/y,v/d)*Tbar + C*max(x/v,y/d)*Abar)
    require(0 < SLOPE*R < 1 and bound < 154, "majorization failed")
    require(R > F((N+2)**2, (N+1)**2), "ratio for weighted tail")
    E = 3**154 / R**(N+1)
    require(E < F(1,10**26), "insufficient degree")
    print("majorant integral", bound, "< 154")
    print("value tail < 10^-26 and coefficient second-moment tail < (N+1)^2 * 10^-26")
    return E


def recurrence():
    # (target, source, shift in q, derivative of source, weight in x)
    # Every state is a row minor, in order X, Y, Z, V, D.
    B3, B4 = a_power(3), a_power(4)
    remainder = [0] + [-c for c in B3[1:]]
    return [
        (0,1,0,False,[1]), (0,0,0,True,remainder),
        (1,2,0,False,[2]), (1,0,1,False,[S*c for c in T]),
        (2,3,0,False,[1]),
        (3,4,0,False,[1]), (3,0,1,False,[-C*c for c in B4]), (3,3,0,True,remainder),
        (4,3,1,False,[S*c for c in T]), (4,1,1,False,[-C*c for c in a_power(1)])
    ]


def new_row(n, data, operators):
    # data[r][j][k] holds r! * 5^r times [x^r q^k] of state j.
    out = [[0]*(n+2) for _ in range(5)]
    falling = [1]
    for j in range(1,5):
        falling.append(falling[-1]*(n-j+1))
    for target,source,shift,differentiated,polynomial in operators:
        row = out[target]
        for j, coeff in enumerate(polynomial):
            if not coeff or j>n:
                continue
            m = n-j+int(differentiated)
            weight = strict_int(coeff*L**(n+1-m)*falling[j])
            for k, val in enumerate(data[m][source]):
                if val:
                    row[k+shift] += weight*val
    for row in out:
        while len(row)>1 and row[-1]==0:
            row.pop()
    return out


def validate_low(data):
    # Independent direct four-state series for the two initial conditions
    # at q=0 and several other rational q. All derivatives are simple
    # convolutions here, with a^{-3} expanded directly.
    m = max(data)
    for q in (F(0),F(1,8), F(1), F(-3,5), F(2)):
        sol = [[[F(0)],[F(0)],[F(1-i)],[F(i)]] for i in (0,1)]
        def at(p, n):
            return sum(c*p[n-j] for j,c in enumerate(inverse) if j<=n)
        inverse = [comb(k+2,2)*SLOPE**k for k in range(m+1)]
        for r in range(m):
            for u,v,p,h in sol:
                u.append(v[r]/(r+1))
                v.append(at(p, r)/(r+1))
                p.append((h[r]+S*q*sum(c*v[r-j] for j,c in enumerate(T) if j<=r))/(r+1))
                h.append(C*q*(u[r]-(SLOPE*u[r-1] if r else 0))/(r+1))
        scale = 1
        for r in range(m+1):
            if r:
                scale *= L*r
            for i,(a,b) in enumerate(((0,1),(0,2),(0,3),(1,3),(2,3),(1,2))):
                w = sum(sol[0][a][j]*sol[1][b][r-j]-sol[1][a][j]*sol[0][b][r-j]
                        for j in range(r+1))
                f = data[r][(0,1,2,3,4,2)[i]]
                require(w*scale == sum(v*q**k for k,v in enumerate(f)), "minor mismatch")
    print("direct 4-by-2 system agrees on all six minors through x^", m, "at five q values")


def polynomial():
    op = recurrence()
    data = {0: [[0],[0],[0],[0],[1]]}
    total, den = [1], 1
    for r in range(1, N+1):
        data[r] = new_row(r-1, data, op)
        if r == 14:
            validate_low(data)
        if r >= 14:
            for key in list(data):
                if key < r-4:
                    del data[key]
        den *= L*r
        d = data[r][4]
        total.extend([0]*max(len(d)-len(total),0))
        total = [v*(L*r) for v in total]
        for k,v in enumerate(d):
            total[k] += v
    require(total[0] == den, "zero-speed normalization")
    return total,den


def show_signs(total, den):
    runs = []
    for k,c in enumerate(total):
        sig = '+' if c>0 else '-' if c<0 else '0'
        if not runs or runs[-1][1] != sig:
            runs.append((k,sig))
    print("x-degree", N, "q-degree", len(total)-1, "sign runs start at", runs[:20])
    print("first ten coefficients of P, lower bounds in 10^-6 units", [int(c*10**6//den) for c in total[:10]])


def unimodality(total, den, E):
    # Find a sign threshold h.  For q>0 the sign of (D'(q)/q^(h-1))'
    # is that of sum k(k-h)d_k q^(k-1). Factor out an extra q if h=1.
    for h in range(1, len(total)):
        j = 2 if h==1 else 1
        v = [k*(k-h)*c for k,c in enumerate(total)]
        low = v[j]+sum(min(0,x) for x in v[j+1:])
        # For every omitted x-row r>N and k<=r, k*abs(k-h)<=r^2.
        if low > 0 and F(low,den) > (N+1)**2*E:
            print("h",h,"strict lower bound after removing q^",j-1,
                  "in 10^-6 units", (F(low,den)-(N+1)**2*E)*10**6//1)
            return h
    raise ArithmeticError("unimodality test inconclusive")


POINTS = [
    ("0",1), ("0.5",1), ("0.6",1),
    ("1.0336",1), ("1.033632",1), ("1.033632282409",1),
    ("1.033632282409018",1), ("1.03363228240901830",1),
    ("1.03363228240901831",-1), ("1.033632282409019",-1),
    ("1.033632282410",-1), ("1.033633",-1), ("1.0337",-1),
    ("5.6805",-1), ("5.680851",-1), ("5.680851854246",-1),
    ("5.680851854246942",-1), ("5.68085185424694251",-1),
    ("5.68085185424694252",1), ("5.680851854246943",1),
    ("5.680851854247",1), ("5.680851854248",1),
    ("5.680854",1), ("5.681",1), ("5.6813",1), ("10",1), ("20",1)
]


def signs(total, den, E):
    last = F(-1)
    changes = []
    for label,expected in POINTS:
        s = F(label)
        q = (s/MAXSPEED)**2
        require(last<s<=MAXSPEED,"speed ordering")
        r,d = q.numerator,q.denominator
        num, mul = total[-1], 1
        for c in reversed(total[:-1]):
            mul *= d
            num = num*r + c*mul
        # Only rounded *outward* to give a human-readable interval.
        order = 10**22
        lo = (num*order)//(mul*den)-1
        hi = lo+3
        require(E*order<1, "rounding")
        require((lo>0 if expected==1 else hi<0), label)
        print(label, "sign", expected, "enclosed by", lo, hi, "times 10^-22")
        if last>=0 and expected!=prev:
            changes.append((str(s-last), last, s))
        last, prev = s, expected
    require(len(changes)==2 and all(y-x == F(1,10**17) for _,x,y in changes), "brackets")
    print("two sign changes between checking points, each in width 10^-17")


if __name__=="__main__":
    start = datetime.now(timezone.utc)
    cpu, wall = process_time(), monotonic()
    question = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent/"follow-review/engineering/support/question.md"
    require(sha256(question.read_bytes()).hexdigest() == QUESTION,"question has changed")
    print("support/question.md SHA-256", QUESTION, "python",sys.version.split()[0], "start", start.isoformat(),flush=True)
    E = majorant()
    total, denominator = polynomial()
    show_signs(total, denominator)
    unimodality(total, denominator, E)
    signs(total, denominator, E)
    print("CPU seconds",process_time()-cpu,"wall seconds",monotonic()-wall)
