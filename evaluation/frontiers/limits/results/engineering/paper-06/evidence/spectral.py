"""Integer certificate for orders 49 and 50. Run with assertions enabled."""
from math import comb

S = 100000000
# Triples multiply q_s^(4)(b) times 1, x and x^2-4, in that order.
plus = [
    (39165000, 24205859, 7628470),
    (-237732, -1600927, -588812),
    (89419, 134519, 89419),
    (-4913, -25187, 0),
    (695, 695, 695),
    (-1205, -61, 0),
]
minus = [
    (-38774000, -24317684, -7530072),
    (264724, 1496775, 665191),
    (6900, -162889, -63491),
    (-4454, 9200, 9200),
    (2300, -471, -13),
    (-547, 0, 0),
]

def eval_table(table, d, x, b):
    q = [1, b, b*b-d]
    for s in range(3,6):
        q.append(b*q[-1]-(d-1)*q[-2])
    return sum(v*(a+c*x+e*(x*x-4)) for v,(a,c,e) in zip(q,table))

def to_cubic(table):
    out = [list(row) for row in table]
    for i,j,multiple in [(0,2,-1), (1,3,-2), (0,4,-3), (2,4,-3),
                         (1,5,-3), (3,5,-4)]:
        for k in range(3):
            out[i][k] += multiple*table[j][k]
    # Compare polynomials of degree <=2 in x and <=5 in b.
    for x in range(3):
        for b in range(6):
            assert eval_table(out,3,x,b) == eval_table(table,4,x,b)
    return out

def add(p,q):
    r = [0]*max(len(p),len(q))
    for a in [p,q]:
        for i,v in enumerate(a):
            r[i] += v
    return r

def mul(p,q):
    r = [0]*(len(p)+len(q)-1)
    for i,a in enumerate(p):
        for j,b in enumerate(q):
            r[i+j] += a*b
    return r

def expansion(table):
    # Ascending powers of x.
    f = [-3,-6,1,1]
    q = [[1],f,add(mul(f,f),[-4])]
    for s in range(3,6):
        q.append(add(mul(f,q[-1]),mul([-3],q[-2])))
    p = [0]
    for row,(a,c,e) in zip(q,table):
        p = add(p,mul(row,[a-4*e,c,e]))
    while p[-1]==0:
        p.pop()
    assert len(p)<=18
    for x in range(-9,9):
        assert sum(v*x**i for i,v in enumerate(p)) == eval_table(
            table,4,x,x**3+x**2-6*x-3)
    return p

D = 100000
outer = [(-306444,-228514), (-122188,17249), (189195,250702)]

def fnum(a):
    return a**3 + a*a*D - 6*a*D**2 - 3*D**3

# These three disjoint intervals bracket a root each of both cubics.
for i,(l,r) in enumerate(outer):
    sign = -1 if i==1 else 1
    assert sign*fnum(l)<-4*D**3 and sign*fnum(r)>4*D**3

def min_control(p,l,r,parts=8):
    """Floor of minimum Bernstein coefficient on equal subintervals."""
    m = len(p)-1
    N = D*parts
    bounds = []
    for i in range(parts):
        L = parts*l+i*(r-l)
        R = L+(r-l)
        for j in range(m+1):
            num = sum(
                v*N**(m-k)*comb(k,a)*L**(k-a)*R**a*comb(m-k,j-a)
                for k,v in enumerate(p)
                for a in range(max(0,j+k-m),min(j,k)+1)
            )
            den = comb(m,j)*N**m
            bounds.append(num//den)
    return min(bounds)

for table,sign in [(plus,1),(minus,-1)]:
    p = expansion(table)
    minima = [min_control(add(p,[-sign*S*int(i==2)]),l,r)
              for i,(l,r) in enumerate(outer)]
    print("sign",sign,"degree",len(p)-1,"power coefficients",p)
    print("floor of minimum controls",minima)
    assert min(minima)>0

# For each d, T_s = n*d*(d-1)^(s-1) for s >= 1.
for d in [3,4]:
    n = 53-d
    T = [n]+[n*d*(d-1)**(s-1) for s in range(1,6)]
    for tab,sign in [(plus,1),(minus,-1)]:
        t = to_cubic(tab) if d==3 else tab
        principal = eval_table(t,d,4,d)
        base = n*t[0][0]-principal
        print("n",n,"sign",sign,"table",t)
        if sign==1:
            a,c,e = t[2]
            assert a==e>=0 and c-a==45100
            assert max(t[3]+t[5])<=0 and list(t[4])==[695]*3
            extra = a*T[2] + (c-a)*2*(d-1)*n + 695*T[4]
            limit = 18*S
        else:
            assert max(t[5])<=0
            assert max(t[2][1:]+t[4][1:])<=0
            assert max(t[3])==9200 and t[4][0]==2300
            if d==3:
                assert t[2][0]==0
                extra = 9200*T[3]+2300*T[4]
            else:
                assert t[2][0]==3*2300
                # 4*(u3+v3+w3)+u4+3*u2 <= 4*T[3].
                extra = 2300*4*T[3]
            limit = -17*S
        print("principal",principal,"base",base,"extra <=",extra,
              "sum <=",base+extra,"<",limit)
        assert base+extra<limit
