"""Direct and numerical checks of the two-copy rule. See two_rows.md.

Coordinates are projected independently. For a fixed first coordinate,
the largest eigenvalue of v P - w Q decreases with w while the opposite
of the smallest increases. Minimize their maximum at their crossing,
or an endpoint. Then bisect the first coordinate. Both interval endpoints
are included. Neither calculation uses the proposed closed form.
"""
import argparse
import json
from pathlib import Path
from time import perf_counter, process_time
import numpy as np

from two_rows import greatest


def need(ok, message):
    if not ok:
        raise ArithmeticError(message)


def matrices(x, sigma):
    m=x.shape[-1]
    h=x.conj()[...,None]*x[...,None,:]
    pooled=sigma*np.eye(m)+h.mean(axis=-3)
    scale=np.linalg.inv(np.linalg.cholesky(pooled))
    return scale[...,None,:,:] @ (.5*h) @ scale.conj().swapaxes(-1,-2)[...,None,:,:]


def projection(p,q,beta):
    # Simultaneously process all the test instances of the same dimension.
    def magnitude(v):
        lo=-np.ones_like(v)
        hi=np.ones_like(v)
        for _ in range(42):
            w=(lo+hi)/2
            vals=np.linalg.eigvalsh(v[...,None,None]*p-w[...,None,None]*q)
            go=vals[...,0]+vals[...,-1]>0
            lo,hi=np.where(go,w,lo),np.where(go,hi,w)
        return np.maximum(vals[...,-1],-vals[...,0])
    lo=np.zeros(p.shape[:-2])
    hi=np.ones_like(lo)
    for _ in range(39):
        v=(lo+hi)/2
        fit=magnitude(v)<=beta+1e-12
        lo,hi=np.where(fit,v,lo),np.where(fit,hi,v)
    return lo


def direct(x,t,sigma):
    """Use the original regularized systems in coefficient space."""
    m=x.shape[-1]
    eye=np.eye(m)
    w=np.eye(2)*t[...,None,:]+(1-t[...,None,:])/2
    z=x.conj().swapaxes(-1,-2)
    pooled=sigma*eye+z @ x/2
    local=sigma*eye+z[...,None,:,:] @ (w[...,None]*x[...,None,:,:])
    chol=np.linalg.cholesky(pooled)
    inv=np.linalg.inv(local).mean(axis=-3)
    gap=np.linalg.eigvalsh(chol.conj().swapaxes(-1,-2) @ inv @ chol-eye)
    need(np.min(gap)>-1e-9,"Inverse Jensen")
    return gap[...,-1]


def run():
    rng=np.random.default_rng(42195)
    out=[]
    for m in (1,2,5,8):
        for sigma in (.25,2.2):
            x=rng.normal(size=(15,2,m))+1j*rng.normal(size=(15,2,m))
            x[:5]=x[:5].real
            x[0]=0
            x[1,0]=0
            x[2,0]=x[2,1]
            x[3,1]=.01*x[3,0]
            x[4,1]=x[4,0]+1e-9*x[4,1]
            x[5,1]=1j*x[5,0]
            x[6,1]=2j*x[6,0]
            if m>1:
                x[7]=0
                x[7,0,0],x[7,1,1]=.2,4.
            e=.125
            beta=(e/(1+e))**.5
            proposed=greatest(x,sigma)
            need(np.allclose(proposed[0],1) and np.allclose(proposed[2],1),"Equal rows")
            swap=greatest(x[:,::-1],sigma)[:,::-1]
            need(np.max(abs(swap-proposed))<1e-10,"Exchange")
            p,q=np.moveaxis(matrices(x,sigma),1,0)
            oracle=np.stack([projection(p,q,beta),projection(q,p,beta)],axis=1)
            errors=np.max(abs(oracle-proposed),axis=-1)
            need(np.max(errors)<2e-8,"Coordinate oracle")
            gaps=direct(x,proposed,sigma)
            need(np.max(gaps)<e+1e-9,"Realized discrepancy")
            for j in (0,1):
                raised=proposed.copy()
                raised[:,j]+=.01*(1-raised[:,j])
                fail=direct(x,raised,sigma)
                need(np.all(fail[proposed[:,j]<1-1e-5]>e),"Nonmaximal contrast")
            trials=rng.uniform(-1,1,size=(len(x),256,2))
            vals=np.linalg.eigvalsh(trials[:,:,0,None,None]*p[:,None]-trials[:,:,1,None,None]*q[:,None])
            feasible=np.max(abs(vals),axis=-1)<=beta
            need(np.all((trials-proposed[:,None,:])[feasible]<1e-9),"Feasible perturbation dominates")
            values=np.linalg.eigvalsh(p-q)
            j=np.max(abs(values),axis=-1)
            common=np.divide(beta,j,out=np.ones_like(j),where=j>beta)
            need(np.all(proposed>=common[:,None]-1e-9),"Symmetric point dominates")
            for i in range(len(x)):
                out.append(dict(m=m,sigma=sigma,sample=i,proposal=proposed[i].tolist(),oracle=oracle[i].tolist(),
                                reversed=swap[i].tolist(),symmetric=float(common[i]),
                                projected_error=float(errors[i]),gap=float(gaps[i]),
                                feasible=int(feasible[i].sum()),probes=256))
    need(any(sum(r["proposal"])>2*r["symmetric"]+.01 for r in out),"No strict improvement")
    return out


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out",type=Path)
    args=cli.parse_args()
    t=perf_counter(),process_time()
    rows=run()
    log=dict(seed=42195,epsilon=.125,rows=rows,wall_s=perf_counter()-t[0],cpu_s=process_time()-t[1])
    with args.out.open("x") as f:
        json.dump(log,f,indent=2,allow_nan=False)
        f.write("\n")
    print(len(rows),"systems",sum(r["feasible"] for r in rows),"feasible perturbations",
          max(r["projected_error"] for r in rows),"worst coordinate error")
