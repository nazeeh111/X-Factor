"""Compare literal extra-axis circular convolution with singleton consensus.

One spatial bin at a time. No calls to the CDL solver or to an FFT library.
"""
from cmath import exp
from itertools import product
from math import fsum,pi,sqrt
from random import Random


def need(ok,reason):
    if not ok:
        raise ArithmeticError(reason)


def solve(matrix,values):
    a=[row+[y] for row,y in zip(matrix,values,strict=True)]
    for i in range(len(a)):
        largest=max(range(i,len(a)),key=lambda j:abs(a[j][i]))
        a[i],a[largest]=a[largest],a[i]
        d=a[i][i]
        need(abs(d)>1e-10,"Singular system")
        a[i]=[v/d for v in a[i]]
        for j in range(len(a)):
            if i!=j:
                a[j]=[v-a[j][i]*w for v,w in zip(a[j],a[i])]
    return [r[-1] for r in a]


def compare(seed,k,m,c,sigma):
    rand=Random(seed)
    def number():
        return complex(rand.uniform(-1,1),rand.uniform(-1,1))
    # X rows have m filter coefficients. Right sides share the same X.
    x=[[number() for _ in range(m)] for _ in range(k)]
    op=[[x[(j-lag)%k][f] for lag in range(k) for f in range(m)] for j in range(k)]
    h=[[sum(r[i].conjugate()*r[j] for r in op)+sigma*(i==j)
        for j in range(k*m)] for i in range(k*m)]
    results=[[] for _ in range(4)]
    def transform(table,j):
        return [sum(row[f]*exp(-2j*pi*j*i/k) for i,row in enumerate(table))
                for f in range(len(table[0]))]
    for _ in range(c):
        g=[number() for _ in range(m)]
        u=[[number() for _ in range(m)] for _ in range(k)]
        y=[[number()] for _ in range(k)]
        z=[[g[f]*(i==0)-u[i][f] for f in range(m)] for i in range(k)]
        rhs=[sum(r[i].conjugate()*t[0] for r,t in zip(op,y))+sigma*z[i//m][i%m]
             for i in range(k*m)]
        full=solve(h,rhs)
        literal=[[full[m*i+f] for f in range(m)] for i in range(k)]
        results[0].append((literal,[a+b for a,b in zip(literal[0],u[0])]))
        for index,(scale,penalty) in enumerate(((1.,sigma),(sqrt(k),sigma/k),(sqrt(k),sigma)),1):
            blocks=[]
            means=[]
            for j in range(k):
                row=[v/scale for v in transform(x,j)]
                target=transform(y,j)[0]/scale
                dual=transform(u,j)
                center=[a-b for a,b in zip(g,dual)]
                residual=target-sum(a*b for a,b in zip(row,center))
                alpha=residual/(penalty+sum(abs(v)**2 for v in row))
                step=[v+alpha*w.conjugate() for v,w in zip(center,row)]
                blocks.append(step)
                means.append([a+b for a,b in zip(step,dual)])
            inverse=[[v/k for v in transform(blocks,-i)] for i in range(k)]
            results[index].append((inverse,[sum(t)/k for t in zip(*means)]))

    def observations(group):
        # All local solutions, the projection input, and each jointly normalized atom.
        vec=[v for layers,_ in group for row in layers for v in row]
        for atom in zip(*(mean for _,mean in group)):
            norm=sqrt(fsum(abs(x)**2 for x in atom))
            need(norm>1e-9,"Uninformative projected filter")
            vec.extend(atom)
            vec.extend(a/norm for a in atom)
        return vec
    baseline=observations(results[0])
    return [max(abs(a-b) for a,b in zip(baseline,observations(group),strict=True))
            for group in results[1:]]


def check():
    cases=list(product(range(30,34),(2,3,5),(1,4),(1,3),(.4,2.2)))
    values=[compare(*settings) for settings in cases]
    same,scaled,wrong=map(list,zip(*values))
    need(max(same+scaled)<2e-11 and min(wrong)>1e-3,"Wrong DFT correspondence")
    print(len(cases),"extra-axis problems. Largest absolute errors",max(same),max(scaled),
          "smallest maximum error without penalty rescaling",min(wrong))


if __name__=="__main__":
    check()
