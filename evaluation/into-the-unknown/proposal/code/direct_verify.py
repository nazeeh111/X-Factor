"""Check small matrix witnesses using just NumPy and the saved Grams.

This program never calls the optimizer, the raw-channel solver or a training
routine. The feasible common contrast is recomputed by scalar bisection.
Only the optional bound from commuting.py is imported from the proposal.
"""
import argparse
import json
from pathlib import Path
from time import perf_counter,process_time

import numpy as np
from commuting import lower_bound


def need(ok,what):
    if not ok:
        raise ArithmeticError(what)


def herm(a):
    return (a+a.conj().swapaxes(-2,-1))/2


def matrices(grams,sigma):
    g=grams.shape[-1]
    need(np.max(abs(grams-herm(grams)))<1e-8 and np.min(np.linalg.eigvalsh(grams))>-1e-8,
         "Invalid Gram")
    # Recover a Hermitian root of G(I+G)^(-1) from stored input products.
    metric=herm(np.eye(g)-np.linalg.inv(np.eye(g)+grams/(g*sigma)))
    s,v=np.linalg.eigh(metric)
    need(s.min()>-1e-10 and s.max()<1+1e-10,"Normalized Gram")
    root=(v*np.sqrt(np.maximum(s,0))[:,None,:])@v.conj().transpose(0,2,1)
    p=root.conj()[:,:,:,None]*root[:,:,None,:]
    return p,np.eye(g)-p.sum(axis=1)


def response(w,p,tau):
    g=w.shape[-1]
    h=tau[:,None]+g*np.einsum("nbi,nijk->nbjk",w,p)
    average=herm(np.linalg.inv(h).mean(axis=1))-np.eye(g)
    values=np.linalg.eigvalsh(average)
    need(values.min()>-1e-9,"Below Jensen")
    return values[:,-1],h


def check(grams, mass, mu, sigma, epsilon):
    n,g,_=grams.shape
    need(mass.shape==(n,g,g) and mu.shape==(n,) and
         min(mu)>=0 and mass.min()>=0 and np.max(abs(mass.sum(axis=1)-1))<=1e-10,
         "Invalid certificate")
    p,tau=matrices(grams,sigma)
    attained,h=response(mass,p,tau)
    need(attained.max()<=epsilon+1e-9,"Inverse constraint")
    baseline=np.broadcast_to(np.eye(g),mass.shape)
    before,_=response(baseline,p,tau)
    zero=mu==0
    need(np.all(before[zero]<=epsilon+1e-9) and np.all(before[~zero]>epsilon-1e-9)
         and np.all(mass[zero]==baseline[zero]),"Identity dispatch")
    high=1-np.trace(mass,axis1=1,axis2=2)/g
    low=np.zeros(n)
    symmetric=np.zeros(n)
    hit=~zero
    if np.any(hit):
        # Solve the inverse constraint independently for the common-contrast family.
        u=p[hit]
        a,b=np.zeros(len(u)),np.ones(len(u))
        for _ in range(45):
            mid=(a+b)/2
            w=(1/g+mid[:,None,None]*(np.eye(g)-1/g))
            scores,_=response(w,u,tau[hit])
            a,b=np.where(scores<=epsilon,mid,a),np.where(scores<=epsilon,b,mid)
        symmetric[hit]=(1-a)*(g-1)/g
        # Assemble the dual witness block by block, using the supplied mu.
        size=g*g
        consensus=np.kron(np.ones((g,g))/(g*(1+epsilon)),np.eye(g))
        cone=np.broadcast_to(-consensus,(len(u),size,size)).astype(complex)
        for i in range(g):
            sl=slice(g*i,g*(i+1))
            cone[:,sl,sl]+=h[hit,i]
        need(np.min(np.linalg.eigvalsh(cone))>0,"Primal matrix must be strictly feasible for the witness")
        y=herm(np.linalg.solve(cone,np.broadcast_to(np.eye(size),cone.shape)))*mu[hit,None,None]
        need(np.min(np.linalg.eigvalsh(y))>=-1e-10,"Indefinite dual")
        # <Y,D0> = <Y,D(W)> minus the contribution of all nonnegative masses.
        marginal=np.empty((len(u),g,g))
        for i in range(g):
            sl=slice(g*i,g*(i+1))
            marginal[:,i]=g*np.einsum("nab,ncba->nc",y[:,sl,sl],u).real
        gain=marginal+np.eye(g)
        slack=gain.max(axis=1)[:,None,:]-gain
        complementarity=np.einsum("nab,nba->n",y,cone).real
        need(np.max(abs(complementarity-size*mu[hit]))<1e-9,"Complementarity")
        width=(complementarity+(slack*mass[hit]).sum(axis=(1,2)))/g
        low[hit]=high[hit]-width
        need(np.all(width>=-1e-9) and np.max(width)<=1e-5+1e-9,"Uncontrolled certificate")
        need(np.max(low-symmetric)<=1e-9,"Inconsistent symmetric control")
    return low,high,symmetric,attained


def verify(folder):
    start=perf_counter(),process_time()
    rows=[json.loads(line) for line in (folder/"results/design.jsonl").read_text().splitlines()]
    with np.load(folder/"grams.npz",allow_pickle=False) as f:
        grams=f["grams"]
    with np.load(folder/"results/witness.npz",allow_pickle=False) as f:
        w,mu=f["mass"],f["mu"]
    need(grams.shape==w.shape==(30,32,17,3,3) and mu.shape==w.shape[:-2] and
         len(rows)==30,"Incomplete measurements")
    stats=[]
    for gram,weights,multiplier,row in zip(grams,w,mu,rows,strict=True):
        raw=gram.reshape(-1,3,3)
        low,high,same,actual=check(raw,weights.reshape(-1,3,3),multiplier.reshape(-1),2.2,.125)
        begin=process_time()
        bound=lower_bound(raw,2.2)
        paid=process_time()-begin
        need(max(bound-high)<1e-9,"Column lower bound exceeds feasible cost")
        for field,expected in (("lower",low.mean()),("upper",high.mean()),("symmetric",same.mean()),
                               ("max_width",max(high-low)),("mean_width",(high-low).mean())):
            need(abs(expected-row[field])<1e-8,"Difference in "+field)
        need(int(np.sum(high<same-1e-8))==row["better_common"] and
             int(np.sum(multiplier==0))==row["identity"],"Comparator counts")
        stats.append(dict(index=row["index"],maximum_error=float(max(actual)),
                          minimum_gap=float(min(high-low)),maximum_gap=float(max(high-low)),
                          mean_bound=float(bound.mean()),column_cpu_s=paid,
                          positive=int((bound>1e-10).sum()),maximum_slack=float(max(high-bound))))
    return dict(rows=stats,cpu_s=process_time()-start[1],wall_s=perf_counter()-start[0])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    args=p.parse_args()
    print(json.dumps(verify(args.folder),indent=2,allow_nan=False))
