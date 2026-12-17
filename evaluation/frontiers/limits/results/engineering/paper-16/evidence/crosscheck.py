# Independent check of coefficients as printed in report.md by direct
# homogeneous substitution of integer linear forms, no interpolation.
import re, ast
from math import comb
report=open('report.md').read()
rows=[ast.literal_eval(r) for r in re.findall(r'^[LU] = (\([\s\d,\-]*\))',report,re.M)]
assert len(rows)==4
def mult(*args):
    p=[1]
    for a in args:
        q=[0]*(len(p)+len(a)-1)
        for i,u in enumerate(p):
            for j,v in enumerate(a):
                q[i+j]+=u*v
        p=q
    return p
def add(*args):
    c=[0]*max(len(a) for a in args)
    for a in args:
        for j,v in enumerate(a):
            c[j]+=v
    return c
def scale(d,v):
    return [d*t for t in v]
def check(row,n,N,a,b,D,sign,target,depth=0):
    x=[a,b]
    H=[[1]]
    for j in range(n):H.append(mult(H[-1],[D,D]))
    X2=mult(x,x)
    E=add(X2,scale(-4,H[2]))
    Q=add(scale(3,H[2]),scale(-1,mult(x,H[1])),scale(-1,X2))
    B=add(mult(x,X2),mult(X2,H[1]),scale(-6,mult(x,H[2])),scale(-3,H[3]))
    if N==50:
        BB=mult(B,B)
        BBB=mult(BB,B)
        basis=[[1],x,E,B,mult(x,B),mult(E,B),mult(x,BB),mult(E,BB),mult(Q,BB),BBB,mult(x,BBB)]
    else:
        # explicit polynomials p0 through p5
        B2=mult(B,B); B3=mult(B2,B); B4=mult(B3,B); B5=mult(B4,B)
        p2=add(B2,scale(-4,H[6]))
        p3=add(B3,scale(-7,mult(B,H[6])))
        p4=add(B4,scale(-10,mult(B2,H[6])),scale(12,H[12]))
        p5=add(B5,scale(-13,mult(B3,H[6])),scale(33,mult(B,H[12])))
        g=add(scale(3,mult(Q,H[1])),scale(-1,B))
        basis=[scale(3,v) for v in [[1],x,E,B,mult(x,B),mult(E,B),mult(x,p2),mult(E,p2)]]
        basis += [mult(g,p2),scale(3,p3),scale(3,mult(x,p3)),mult(g,p3),mult(g,p4),scale(3,p5),scale(3,mult(x,p5))]
    assert len(row)==len(basis) and max(map(len,basis))==n+1
    diff=add(scale(-target,H[n]),*[scale(c,mult(v,H[n+1-len(v)])) for c,v in zip(row,basis)])
    diff=scale(sign,diff)
    if min(diff)>0:return 1,min(u//(D**n*comb(n,i)) for i,u in enumerate(diff))
    assert depth<5
    l=check(row,n,N,2*a,a+b,2*D,sign,target,depth+1)
    r=check(row,n,N,a+b,2*b,2*D,sign,target,depth+1)
    return l[0]+r[0],min(l[1],r[1])
for i,row in enumerate(rows):
    N=50-i//2
    sign=2*(i%2)-1
    if N==50:
        traces=[49,-4,-12,-3,-12,-36,-36,-108,-297,-27,-108]
        if sign>0:traces[6]+=200
        n,D,S=10,100,1000000
        bands=[(-300,-275),(-275,-244),(-100,-50),(-50,0),(200,225),(225,245)]
    else:
        traces=[144,-12,-36,-12,-48,-144,-144,-432,-1104,-108,-432,-3312,-9936,-972,-3888]
        if sign>0:traces[6]+=3*294
        n,D,S=16,1000000,3000000000
        bands=[(-3064435,-2285142),(-1221877,172481),(1891954,2507019)]
    value=sum(a*b for a,b in zip(row,traces))
    print(N,sign,value)
    assert 17*S<value<18*S
    margins=[check(row,n,N,a,b,D,sign,S if a>0 else 0) for a,b in bands]
    print(margins)
    assert value==[17389745,17962192,51032402520,53984197662][i]
    assert margins==[
        [(1,472),(1,414),(1,112),(1,499),(1,23),(1,438)],
        [(1,193),(1,757),(1,272),(1,289),(1,371),(1,377)],
        [(2,1085366),(1,120523),(2,870582)],
        [(3,543058),(2,886624),(2,897000)]
    ][i]
