"""Check realized frequency responses against dense coefficient-space systems.

The probes repeat seven trajectories. All real FFT bins including DC are
inspected at the five selected steps. Measurements use the factors passed
to the low-rank solver, including the originally selected target rows.
"""
import argparse
import json
from pathlib import Path
from time import perf_counter,process_time

import numpy as np

from audit import read, need
from experiment import DEFAULT, LOSS, coder
from operators import Update, initial
from samples import digest, problem

STEPS = (1,10,50,100,250)


def adjoint(x):
    return x.conj().swapaxes(-1,-2)


def gram(x):
    return adjoint(x) @ x


def symmetry(a):
    # Only DC and the last column are self-paired in the stored rFFT half.
    edge=a[:,[0,-1]]
    return float(np.max(abs(edge-np.roll(edge[::-1],1,axis=0).conj())))


def pair_check(x,combined,items,chol):
    """Reconstruct both coefficient weights by projecting the constraint.

    At a fixed own contrast, the opposite row should be increased until
    the trace vanishes or its contrast reaches 1. Before that crossing
    the positive eigenvalue dominates and decreases. After crossing,
    minus the smallest eigenvalue dominates and increases. The sweep
    checks the resulting extremal eigenvalues, without using row SVD
    or a determinant formula.
    """
    rows=x @ adjoint(np.linalg.inv(chol))/np.sqrt(2)
    h=gram(rows[...,None,:])
    widths=np.sum(abs(rows)**2,axis=-1)
    beta=1/3
    def magnitude(d):
        return np.max(abs(np.linalg.eigvalsh(d)),axis=-1)
    radius=magnitude(h[...,0,:,:]-h[...,1,:,:])
    common=np.divide(beta,radius,out=np.ones_like(radius),where=radius>beta)
    opt=[]
    for i in (0,1):
        low=np.zeros_like(common)
        high=np.ones_like(low)
        for _ in range(45):
            mid=(low+high)/2
            amount=mid*widths[...,i]
            other=widths[...,1-i]
            opposite=np.divide(amount,other,out=np.ones_like(amount),where=amount<other)
            d=mid[...,None,None]*h[...,i,:,:]-opposite[...,None,None]*h[...,1-i,:,:]
            ok=magnitude(d)<=beta
            low,high=np.where(ok,mid,low),np.where(ok,high,mid)
        opt.append(low)
    t=np.stack(opt,axis=-1)
    need(np.min(t-common[...,None])>=-1e-10,"Symmetric contrast dominates")
    err=0.
    for i, raw in enumerate(items):
        actual=np.concatenate(raw,axis=-1)
        weight=(1+np.array([1,-1])*(-1)**i*t)/2
        # Check squared magnitudes. A tiny error close to zero weight is
        # magnified if one takes the difference of square roots instead.
        err=max(err,float(np.max(abs(abs(actual)**2-weight[...,None]*abs(combined)**2)
                                  /(1+abs(combined)**2))))
    need(err<1e-10,"Two-row weight or row ordering")
    return dict(weight_error=err, share=float(np.mean(1-t)/2),
                symmetric=float(np.mean(1-common)/2))


def probe(x,s,items,sigma):
    """Gram identity, conjugacy and discrepancy for a block of actual solves."""
    g,m=x.shape[-2:]
    combined=np.concatenate((x,s),axis=-1)
    target=gram(combined)
    total=np.zeros_like(target)
    eye=np.eye(m)
    inv=np.zeros_like(gram(x))
    residual=0.
    for wx,ws in items:
        residual=max(residual,symmetry(wx),symmetry(ws))
        total+=gram(np.concatenate((wx,ws),axis=-1))
        inv+=np.linalg.inv(sigma*eye+gram(wx))
    delta=float(np.max(abs(total-target)/(1+abs(target))))
    chol=np.linalg.cholesky(sigma*eye+gram(x)/g)
    gap=np.linalg.eigvalsh(adjoint(chol) @ (inv/g) @ chol-eye)
    need(gap.min()>-1e-9 and gap.max()<.125+1e-9,"Realized discrepancy")
    need(max(delta,residual)<1e-9,"Weighted rows or conjugacy")
    # Independent SVD computation of the common chord on every original row block.
    power=np.linalg.svd(x,compute_uv=False)[...,0]**2
    j=power/(g*sigma+power)
    lo,hi=0.,1.
    for _ in range(55):
        mid=(lo+hi)/2
        if (1/(1+(g-1)*mid)+(g-1)/(1-mid))/g-1<=.125:
            lo=mid
        else:
            hi=mid
    beta=np.divide(lo,j,out=np.ones_like(j),where=j>lo)
    allocation=pair_check(x,combined,items,chol) if g==2 else {}
    return dict(bins=int(power.size),zero=int(np.count_nonzero(power==0.)),**allocation,
                min_gap=float(gap.min()),max_gap=float(gap.max()),
                on_boundary=int(np.count_nonzero(gap[...,-1]>.125-1e-8)),
                augmented_gram_error=delta,conjugacy_error=residual,
                chord=float(np.mean(1-beta)*(1-1/g)))


class Inspected(Update):
    def partition(self,x):
        blocks=list(super().partition(x))
        if self.iteration in STEPS:
            cursor=0
            for group in self.group:
                g=len(group)
                code=np.take(x,group,axis=3)[:,:,0]
                target=np.take(self.s,group,axis=3)[:,:,:,:,0].swapaxes(2,3)
                copies=[(a[:,:,0],b[:,:,:,:,0].swapaxes(2,3)) for a,b in blocks[cursor:cursor+g]]
                need(len(copies)==g,"Incorrect block size")
                self.probes.append(dict(step=self.iteration,group=list(group),
                                        **probe(code,target,copies,self.sigma)))
                cursor+=g
            need(cursor==len(blocks),"Extra copies")
        yield from blocks


def trial(folder,name,method,inspector=Inspected):
    time0=perf_counter(),process_time()
    archived=read(folder/name/"records.json.gz")
    entry=archived["records"][method]
    meta=archived["data"]
    s,d0,inputs=problem(meta["layout"],2,32,8,meta["seed"],channels=meta["channels"],source="mir")
    need(inputs==meta,"Training input changed")
    sparse=coder(initial(d0,s.shape[:2]).reshape(d0.shape),s,3.,0.)
    solver=inspector(d0,s,LOSS[method],2.2)
    solver.probes=[]
    deviation=0.
    mass_error=0.
    for step in range(1,251):
        sparse.solve()
        x=sparse.getcoef()
        solver.iteration=step
        d=solver(x)
        sparse.setdict(d)
        need(solver.stats==entry["group_stats"][step-1],"Recorded sharing changed")
        if step in STEPS and method=="channel-envelope":
            here=[item["chord"] for item in solver.probes if item["step"]==step]
            deviation=max(deviation,abs(solver.stats["same_codes_chord"]-sum(here)/len(here)))
        if step in STEPS and method=="minimal":
            for field,key in (("share","share"),("symmetric","same_codes_symmetric")):
                here=[item[field] for item in solver.probes if item["step"]==step]
                mass_error=max(mass_error,abs(solver.stats[key]-sum(here)/len(here)))
    need(deviation<1e-10 and mass_error<1e-10,"Spectral chord or row mismatch")
    need(digest(d)==entry["summary"]["dictionary_sha256"] and
         digest(x)==entry["summary"]["coefficient_sha256"],"Replayed endpoint differs")
    return dict(run=name,method=method,probes=solver.probes,chord_error=deviation,mass_error=mass_error,
                dictionary_sha256=digest(d),coefficient_sha256=digest(x),
                wall_s=perf_counter()-time0[0],cpu_s=process_time()-time0[1])


def replay(folder):
    for seed in (345,2217,6102):
        yield trial(folder,f"envelopes/channels-{seed}","channel-envelope")
    for layout in ("scalar","vector"):
        for seed in (3209,8263):
            yield trial(folder,f"pairs/{layout}-{seed}","minimal")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    cli.add_argument("--logs",type=Path,default=DEFAULT)
    args=cli.parse_args()
    with args.output.open("x") as out:
        for r in replay(args.logs):
            print(json.dumps(r,allow_nan=False,sort_keys=True),file=out,flush=True)
            print(r["run"],sum(t["bins"] for t in r["probes"]),
                  max(t["max_gap"] for t in r["probes"]),r["chord_error"],flush=True)
