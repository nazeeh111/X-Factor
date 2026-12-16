"""Recalculate the polynomial parts independently from each frozen report."""
import ast
from fractions import Fraction as Rat
from math import gcd, lcm
import re


def check(test, msg):
    if not test:
        raise ValueError(msg)

def trim(c):
    c=list(c)
    while c and not c[-1]:
        c.pop()
    return c

def add(*polys):
    res=[0]*max(map(len,polys))
    for p in polys:
        for k,c in enumerate(p):
            res[k]+=c
    return trim(res)

def times(c,p):
    return trim([c*v for v in p])

def mul(*polys):
    r=[1]
    for p in polys:
        if not p: return []
        r=add(*([0]*j+times(c,r) for j,c in enumerate(p)))
    return r

def dot(c,x):
    check(len(c)==len(x),'coefficient count')
    return sum(a*b for a,b in zip(c,x))

def lin(c,basis):
    check(len(c)==len(basis),'basis degree')
    return add(*(times(a,b) for a,b in zip(c,basis)))

def normalize(p):
    q=trim(p)
    if not q: return []
    scale=lcm(*(v.denominator for v in q))
    r=[int(v*scale) for v in q]
    g=gcd(*r)
    return [a//g for a in r]

def sturm(p):
    # Euclidean remainders. Normalize every polynomial by a positive scalar.
    p=normalize(p)
    check(p,'zero polynomial')
    series=[p]
    d=normalize([i*c for i,c in enumerate(p)][1:])
    while d:
        series.append(d)
        while len(p)>=len(d):
            p=add(p,[0]*(len(p)-len(d))+times(-Rat(p[-1],d[-1]),d))
        p,d=d,normalize(times(-1,p))
    return series

def at(p,t):
    out=0
    for c in reversed(p):
        out=out*t+c
    return out

def positive(p,lo,hi):
    series=sturm(p)
    def changes(t):
        seq=[at(q,t) for q in series]
        check(seq[0]>0,('endpoint',lo,hi,p))
        signs=[a>0 for a in seq if a]
        return sum(a!=b for a,b in zip(signs,signs[1:]))
    check(changes(lo)==changes(hi),('interior root',lo,hi,p))

one=[1]
x=[0,1]
x2=[0,0,1]
f=[-3,-6,1,1]
f2=mul(f,f)
f3=mul(f,f,f)
e=add(x2,[-4])
q=[3,-1,-1]
power=[[0]*k+[1] for k in range(7)]
def bands(d,den,pairs):
    intervals=[(Rat(a,den),Rat(b,den)) for a,b in pairs]
    check(len(intervals)==3 and intervals[0][1]<intervals[1][0]<intervals[1][1]<intervals[2][0],'band ordering')
    for a,b in intervals:
        values=[at(f,a),at(f,b)]
        check(a<b and min(values)<=-d and max(values)>=d,'three roots not bracketed')
    return intervals

# These common enclosures contain the corresponding exact bands.
b3=bands(3,10**7,[(-30000000,-24494897),(-10000000,0),(20000000,24494898)])
b4=bands(4,10**6,[(-3064435,-2285142),(-1221877,172481),(1891954,2507019)])

def sign_check(p,shift=(0,0),sense=1,domains=b3):
    for sub,(a,b) in zip((shift[0],0,shift[1]),domains):
        positive(times(sense,add(p,[sub])),a,b)

def qbasis(y,d):
    values=[one,y,add(mul(y,y),[-d])]
    for _ in range(3):
        values.append(add(mul(y,values[-1]),times(1-d,values[-2])))
    return values

def moments():
    # Count walks returning in the four-regular tree by height.
    m=[]
    level=[1]
    for i in range(7):
        m.append(50*level[0]-4**i)
        out=[0]*(len(level)+1)
        for j,count in enumerate(level):
            if j: out[j-1]+=count
            out[j+1]+=(3 if j else 4)*count
        level=out
    m[6]+=300
    check(dot(f2,m)==141,'sixth power')
    return m
m=moments()

def count_pairs(items):
    pairs=[(u,v) for u in range(50) for v in range(50-u)]
    counts=[]
    for p,l,h in items:
        sign_check(p,(l,h))
        trace=dot(p,m[:len(p)])
        pairs=[(u,v) for u,v in pairs if trace+l*u+h*v>0]
        counts.append(len(pairs))
    check(not pairs,'band counts survive')
    return counts

def paper02(r):
    rows=[list(map(int,line.split()[1:])) for line in r.splitlines() if re.match(r"\s*[LMH]'\s+[-0-9]",line)]
    check(len(rows)==3,'integer rows 02')
    traces=[dot(a,m) for a in rows]
    check(traces==[17048820467,-1446063280,24357594575],'integer traces')
    def do(rows,s):
        l,k,h=rows
        return count_pairs([(times(-1,l),0,s),(times(-1,k),s,-7*s//10),(h,-53*s//100,-s)])
    print('02 integer',traces,do(rows,10**9))
    def hermite(t):
        t=Rat(t)
        check(str(t.numerator)!='0','root parameter')
        g=t*t+t-6
        z=3*t*t+2*t-6
        h=(1+3*t)/z
        b=[g,1+t,1]
        return times(1/(z*z),mul([1+2*h*t,-2*h],b,b))
    a=hermite('-2.77338741165064')
    c=hermite('2.25341803958785')
    triplet=[add(c,times(-Rat(38,10000),f2),[-Rat(1,100000)]),
             add(a,times(-Rat(7,10),c),times(-Rat(64,10000),f2),[-Rat(1,100000)]),
             add(c,times(Rat(53,100),a),times(Rat(38,10000),f2),[Rat(1,100000)])]
    floors=[dot(a,m)*10**6//1 for a in triplet]
    check(floors==[17048820,-1446064,24357594],'Hermite traces')
    print('02 Hermite',floors,do([times(100,a) for a in triplet],100))

def paper06(r):
    tab=[list(map(int,s.replace('−','-').strip('|').split('|'))) for s in r.splitlines() if re.match(r'^\|[0-5]\|',s)]
    check([row[0] for row in tab]==list(range(6)),'06 table')
    for offset,sign in [(1,1),(4,-1)]:
        rows=[row[offset:offset+3] for row in tab]
        bases=[one,x,e]
        polys=[lin(row,bases) for row in rows]
        poly=add(*(mul(w,q) for w,q in zip(polys,qbasis(f,4))))
        sign_check(poly,(0,-sign*10**8),domains=b4)
        for d in (3,4):
            n=53-d
            # Recover the q^(d) basis by triangular subtraction columnwise.
            converted=[[0]*3 for row in rows]
            for j in range(3):
                rem=lin([row[j] for row in rows],qbasis(x,4))
                for k in reversed(range(6)):
                    c=rem[k] if len(rem)>k else 0
                    converted[k][j]=c
                    rem=add(rem,times(-c,qbasis(x,d)[k]))
                check(not rem,'basis residual')
            base=n*converted[0][0]-sum(at(p,4)*at(q,d) for p,q in zip(polys,qbasis(x,4)))
            # Nonnegative u,v,w, weighted sum at most T_k.
            amounts=[n]+[n*d*(d-1)**(k-1) for k in range(1,6)]
            if sign==1:
                a=converted[2][0]
                check(a>=0 and converted[2]==[a,a+45100,a],'mixed trace')
                adj=a*amounts[2]+45100*2*(d-1)*n
                adj+=sum(max(0,*converted[k])*amounts[k] for k in range(3,6))
            elif d==3:
                adj=sum(max(0,*converted[k])*amounts[k] for k in range(2,6))
            else:
                # Coefficientwise domination by 2300 times inequality (2).
                bound=[[6900,0,0],[9200]*3,[2300,0,0],[0]*3]
                check(all(x<=y for s,t in zip(converted[2:],bound) for x,y in zip(s,t)),'trace inequality (2)')
                adj=9200*amounts[3]
            value=base+adj
            check(value<(18 if sign==1 else -17)*10**8,'06 count')
            print('06',n,sign,value)

def paper12(r):
    rows=[list(map(int,s.split())) for s in r.splitlines() if re.match(r'^\d+ ',s) and len(s.split())==11]
    check(len(rows)==7,'12 rows')
    for row in rows:
        check(row[9]>=0>=row[10],'12 mixed signs')
        sign_check(add(row[:7],times(row[9],mul(x,f2)),times(row[10],f3)),row[7:9])
    boundaries=[(0,24,13,0),(0,24,10,0),(0,24,0,19),(0,24,0,17),(0,24,11,18),(0,12,12,18),(12,24,12,18)]
    maxima=[]
    for row,(a,b,n,p) in zip(rows,boundaries):
        maxima.append(max(dot(row,m[:6]+[m[6]+2*t,n,p,164-8*t,-27]) for t in (a,b)))
    check(all(t<0 for t in maxima),'12 trace maxima')
    for a in range(25):
        bounds=[(dot(r[:7],m)+2*a*r[6]+r[9]*(164-8*a)-27*r[10],r[7],r[8]) for r in rows]
        for n in range(50):
            for p in range(50-n):
                check(any(v+l*n+h*p<0 for v,l,h in bounds),'12 survivor')
    print('12',maxima,25*1275)

def paper15(r):
    rows=[list(map(int,s.split())) for s in r.splitlines() if re.match(r'^\s*-\d+ ',s) and len(s.split())==9]
    check(len(rows)==3,'15 rows')
    counts=count_pairs([(times(-1,row[:7]),-row[7],-row[8]) for row in rows])
    check(counts==[528,146,0],'15 count sequence')
    print('15', [dot(row[:7],m) for row in rows],counts)

def paper16(r):
    rows=[ast.literal_eval(s) for s in re.findall(r'^[LU] = (\([\d,\-\s]+\))',r,re.M)]
    check(len(rows)==4,'16 rows')
    for i,row in enumerate(rows):
        if i<2:
            basis=[one,x,e,f,mul(x,f),mul(e,f),mul(x,f2),mul(e,f2),mul(q,f2),f3,mul(x,f3)]
            trace=[49,-4,-12,-3,-12,-36,-36,-108,-297,-27,-108]
            delta=200
            scale=10**6
            domain=b3
        else:
            idx=[(int(s[0]),int(s[1])) for s in '00 10 20 01 11 21 12 22 32 03 13 33 34 05 15'.split()]
            g=[[3],times(3,x),times(3,e),add(times(3,q),times(-1,f))]
            basis=[mul(g[j],qbasis(f,4)[k]) for j,k in idx]
            trace=[3*a for a in [48,-4,-12,-4,-16,-48]]
            trace.extend(-[3,12,36,92][j]*at(qbasis(x,4)[k],4) for j,k in idx[6:])
            delta=3*6*49
            scale=3*10**9
            domain=b4
        upper=i%2
        sign_check(lin(row,basis),(0,-scale),1 if upper else -1,domain)
        if upper:trace[6]+=delta
        check(row[6]>=0 and all(t<=0 if upper else t>=0 for t in row[7:]),'16 signs')
        result=dot(trace,row)
        check(17*scale<result<18*scale,'16 trace')
        print('16',50-i//2,'upper' if upper else 'lower',result)

def paper20(r):
    table=[]
    for line in r.splitlines():
        if not re.match(r'^\| [0-3] \| [\d−]',line):continue
        a=line.replace('−','-').split('|')
        if len(a)==5 and a[2].count(',')==2:
            table.append([list(map(int,col.split(','))) for col in a[2:4]])
    check(len(table)==4,'20 rows')
    for i in range(2):
        rows=[t[i] for t in table]
        p=add(*(mul(row,b) for row,b in zip(rows,[one,f,f2,f3])))
        sign_check(p,(0,-10**6),1 if i else -1)
        base=sum(dot(row,vals) for row,vals in zip(rows,([49,-4,184],[-3,-12,-48],[-9,-36,-144],[-27,-108,-432])))
        rr,u,v=rows[2]
        rr+=4*v
        t,w,unused=rows[3]
        check(not unused,'20 unused')
        if i:
            check(rr==v>=0 and u>=rr and t<=0 and w<=0,'20 upper coefficients')
            base+=rr*450+(u-rr)*200
        else:
            check(min(rr,u,v,t,w)>=0,'20 lower coefficients')
        print('20',i,base)
        check(17*10**6<base<18*10**6,'20 traces')

def test(packet):
    print('moments',m)
    for n,fn in [(2,paper02),(6,paper06),(12,paper12),(15,paper15),(16,paper16),(20,paper20)]:
        fn((packet/f'paper-{n:02}'/'report.md').read_text(encoding='utf8'))
