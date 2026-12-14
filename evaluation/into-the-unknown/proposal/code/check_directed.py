"""Compare unrelated calculations for synthesized local response matrices."""
import argparse
import json
from pathlib import Path
from time import perf_counter,process_time
import numpy as np

from directed import minimize
from direct_verify import check, need
from commuting import classes, lower_bound
from exact_directed import certificate
from two_rows import greatest


def gram(x):
    return x@x.conj().swapaxes(-2,-1)


def loss(w):
    return 1-np.trace(w,axis1=-2,axis2=-1)/w.shape[-1]


def test(g,x):
    z=gram(x)
    w,mu,duration,steps=minimize(x,2.2)
    lo,hi,same,attained=check(z,w,mu,2.2,.125)
    need(np.max(abs(duration-(hi-lo)))<1e-8,"Dual witness disagrees")
    cheap=lower_bound(z,2.2)
    need(max(cheap-hi)<1e-9,"Column bound")
    q=np.roll(np.arange(g),1)
    y=x[:,q].conj()
    v,_,width,_=minimize(y,2.2)
    minimum,maximum=loss(v)-width,loss(v)
    need(np.max(minimum-hi)<1e-8 and np.max(lo-maximum)<1e-8,"Disjoint intervals after exchange")
    if g==2:
        exact=np.mean(1-greatest(x,2.2),axis=-1)/2
        need(np.max(lo-exact)<1e-8 and np.max(exact-hi)<1e-8,"Two-row formula")
    return [dict(g=g,m=x.shape[-1],sample=i,lower=float(lo[i]),upper=float(hi[i]),
                 exchange=[float(minimum[i]),float(maximum[i])],column=float(cheap[i]),
                 symmetric=float(same[i]),observed=float(attained[i]),
                 steps=int(steps[i]), exact=float(exact[i]) if g==2 else None) for i in range(len(x))]


def samples(rng):
    for g in (2,3,4):
        for m in (1,2,5,8):
            x=rng.normal(size=(100,g,m))+1j*rng.normal(size=(100,g,m))
            x[:5]=0
            x[5:7]=x[5:7,:1]
            x[7::10]*=5.
            # Zero padding keeps the dual witness in the same dimension
            # when the checker reconstructs a square root from the Gram.
            yield g,np.pad(x,((0,0),(0,0),(0,max(0,g-m)))),m


def structured(rng):
    for g in (2,3,4,5):
        for kind in ("orthogonal","parallel","groups"):
            p=np.zeros((8,g,g))
            for index in range(g):
                axis={"orthogonal":index,"parallel":0,"groups":index%2}[kind]
                p[:,index,axis]=rng.lognormal(1.5,2.,len(p))
            p[0]=0
            p[1,-1]=0
            if kind=="parallel" and g==3:
                p[2,:,0]=[13,7,1]
            row=np.sqrt(p)*np.exp(1j*rng.uniform(-np.pi,np.pi,p.shape))
            unit,_=np.linalg.qr(rng.normal(size=(g,g))+1j*rng.normal(size=(g,g)))
            x=row@unit
            z=gram(x)
            analytic=np.stack([classes(item) for item in p])
            response=1+analytic@p
            inv=(1+p.mean(axis=1))*np.mean(1/response,axis=1)
            need(inv.max()<=1.125+1e-9,"Class response")
            w,mu,_,_=minimize(x,1.)
            low,high,_,_=check(z,w,mu,1.,.125)
            fit=loss(analytic)
            column=lower_bound(z,1.)
            need(np.max(low-fit)<1e-8 and np.max(fit-high)<1e-8,"Scalar transportation")
            if kind=="orthogonal":
                need(max(abs(column-fit))<1e-10,"Orthogonal optimality")
            if kind=="parallel" and g==3:
                need(abs(fit[2]-(6-8*np.sqrt(3/19))/39)<1e-10,"Exact scalar witness")
            for i in range(len(p)):
                yield dict(g=g,kind=kind,sample=i,lower=float(low[i]),upper=float(high[i]),
                           column=float(column[i]),transport=float(fit[i]),response=float(inv[i].max()))


def controls():
    # Column sums and nonnegativity alone do not enforce the matrix budget.
    z=gram(np.sqrt(np.array([[[13.],[7.],[1.]]])))
    bad=np.eye(3)[None]
    try:
        check(z,bad,np.zeros(1),1.,.125)
    except ArithmeticError as exc:
        need(str(exc)=="Inverse constraint","Incorrect rejection")
    else:
        raise ArithmeticError("Unmixed example passed")
    return certificate()


def run():
    start=perf_counter(),process_time()
    rng=np.random.default_rng(19174)
    exact=controls()
    rows=[]
    for g,x,m in samples(rng):
        rows.extend(dict(item,m=m) for item in test(g,x))
        print(g,m,len(rows),flush=True)
    extra=list(structured(rng))
    return dict(exact=exact,random=rows,structured=extra,seed=19174,
                cpu_s=process_time()-start[1],wall_s=perf_counter()-start[0])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    results=run()
    with args.output.open("x") as f:
        json.dump(results,f,sort_keys=True,allow_nan=False,separators=(",",":"))
        f.write("\n")
    print(len(results["random"]),len(results["structured"]),results["cpu_s"])
