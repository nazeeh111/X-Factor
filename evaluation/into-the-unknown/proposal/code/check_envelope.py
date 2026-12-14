"""Dense controls for diagonal uncertainty in a replicated residual solve."""
import argparse
import json
from pathlib import Path
from time import perf_counter, process_time

import numpy as np

from channel import contrast, copies
from envelope import bounded, root, rule

EPS=.125
RNG=np.random.default_rng(30217)


def check(condition,name):
    if not condition:
        raise AssertionError(name)


def weights(t):
    g=len(t)
    return (1-t)/g+np.diag(t)


def gap(r,w):
    """Explicit inverses in coefficient space, no row-space reduction."""
    g,m=r.shape
    eye=np.eye(m)
    check(np.min(w)>=-1e-14 and np.max(abs(w.sum(axis=0)-1))<2e-12,"Not a partition")
    eigen,basis=np.linalg.eigh(eye+r.conj().T @ r)
    sqrt=(basis*np.sqrt(eigen)) @ basis.conj().T
    avg=sum(np.linalg.inv(eye+g*r.conj().T @ (column[:,None]*r)) for column in w)/g
    value=np.linalg.eigvalsh(sqrt @ avg @ sqrt-eye)
    check(value[0]>-1e-9,"Operator Jensen")
    return float(value[-1])


def worst(w,u):
    g=len(u)
    j=u/(1+u)
    return (1/(1+j*(g*w-1))).mean(axis=0)-1


def as_codes(r):
    return (r*np.sqrt(len(r))).reshape(1,1,1,*r.shape)


def random(shape):
    return RNG.normal(size=shape)+1j*RNG.normal(size=shape)


def envelope_trial(g,m,i):
    u=np.exp(RNG.uniform(-4,4,size=g))
    if not i%2:
        u[0]=0.
    w=RNG.dirichlet(np.ones(g),size=g).T
    beta=root(g,EPS)
    p=random((g,m))
    if i%3==0:
        p[1:]=p[:1]
    r=np.sqrt(u[:,None])*p/np.linalg.norm(p,ord=2)
    c=worst(w,u)
    observed=gap(r,w)
    j=int(np.argmax(c))
    witness=np.zeros((g,1))
    witness[j,0]=np.sqrt(u[j])
    err=abs(gap(witness,w)-c[j])
    orth=abs(gap(np.diag(np.sqrt(u)),w)-c[j])
    check(err<1e-10 and orth<1e-10 and observed<=c[j]+1e-10,"Universal bound")
    t=rule(u,beta)
    opt=weights(t)
    check(max(worst(opt,u))<=EPS+1e-12 and gap(r,opt)<EPS+1e-10,"Minimax feasibility")
    active=t<1-1e-8
    bigger=weights(t+.1*(1-t))
    check(np.all(worst(bigger,u)[active]>EPS),"Sharp diagonal cap")
    a=np.minimum(1,np.diag(w))
    best=a*np.eye(g)+(1-a)/(g-1)*(1-np.eye(g))
    check(np.all(worst(best,u)<=c+1e-12),"Equal off-diagonal weights")
    row_codes=as_codes(r)
    picked,spectral=bounded(row_codes,1)
    q=picked[0,0]
    safe=gap(r,weights(q))
    check(safe<=EPS+1e-10 and np.mean(q)+1e-12>=spectral.item(),"Data-adapted feasibility")
    chord=float(contrast(row_codes,1,"chord").item())
    check(abs(chord-spectral.item())<1e-11,"Spectral implementation")
    z=(q/beta-1)
    packmax=np.linalg.eigvalsh(r.conj().T @ (z[:,None]*r))[-1]
    check(packmax<1+1e-10,"Packing certificate")
    order=RNG.permutation(g)
    after=bounded(as_codes(r[order]),1)[0][0,0]
    check(max(abs(after-q[order]))<1e-10,"Relabeling")
    return dict(g=g,m=m,trial=i,u=u.tolist(),arbitrary_worst=float(c[j]),observed=observed,
                attainment_error=float(err),orthogonal_error=float(orth),
                active_columns=int(active.sum()),selected_gap=safe,contrast=q.tolist(),
                chord=chord,packing_max=float(packmax))


def tied_permutation():
    # The score comparison used to select different certificates after
    # cyclic shifts. Keep the strict comparison as a diagnostic only.
    x=(0.7754032467488263*np.array([1.,1.,.4])).reshape(1,1,1,3,1)
    legacy=[]
    fixed=[]
    for k in range(3):
        inputs=np.roll(x,k,axis=3)
        r=inputs[:,:,0].astype(np.complex128)/np.sqrt(3)
        gram=r @ r.conj().swapaxes(-1,-2)
        row=rule(np.sum(abs(gram),axis=-1),root(3,EPS))
        chosen,chord=bounded(inputs,1)
        previous=np.where(row.mean(axis=-1,keepdims=True)>chord,row,chord)
        check(np.max(abs(chosen-chord))<1e-13,"Numerical tie must favor chord")
        legacy.append(np.roll(previous[0,0],-k).tolist())
        fixed.append(np.roll(chosen[0,0],-k).tolist())
    check(np.ptp(fixed,axis=0).max()<1e-13,"Permutation at tied scores")
    return dict(strict=legacy,guarded=fixed)


def negative():
    # Four channels with two identical rows and two zero rows.
    # Replacing a matrix upper bound by the diagonal of a Gram is unsafe.
    b=root(4,EPS)
    k=b/(1-b)
    r=np.sqrt(k)*np.array([[1.],[1.],[0.],[0.]])
    raw=rule(np.diag(r @ r.T),b)
    chosen=bounded(as_codes(r),1)[0][0,0]
    unsafe,safe=gap(r,weights(raw)),gap(r,weights(chosen))
    check(abs(unsafe-4*EPS/3)<2e-12 and safe<=EPS+1e-12,"Unsafe diagonal replacement")
    r=np.diag([.1,.8,2.])
    q=bounded(as_codes(r),1)[0][0,0]
    matrix=contrast(as_codes(r),1,"matrix").item()
    check(np.mean(q)>matrix+.1 and abs(gap(r,weights(q))-EPS)<1e-12,"Strict improvement")
    shared=as_codes(r)
    y=np.arange(3,dtype=float).reshape(1,1,1,3,1)+1
    actual=list(copies(shared,y,q.reshape(1,1,-1)))
    w=weights(q)
    cost=[]
    for p,(a,s) in enumerate(actual):
        mult=w[p]**.5
        check(np.max(abs(a[0,0,0]-shared[0,0,0]*mult[:,None]))<1e-12 and
              np.max(abs(s[0,0,0]-y[0,0,0]*mult[:,None]))<1e-12,"Realization")
        cost.append(float(np.sum(abs(a-s)**2)))
    check(abs(sum(cost)-np.sum(abs(shared-y)**2))<1e-11,"Consensus loss")
    ones=np.ones((3,1))
    selected=bounded(as_codes(ones),1)[0][0,0]
    unshared=gap(ones,np.eye(3))
    check(unshared<2e-12 and max(selected)<.9,"Conservatism for equal rows")
    return dict(unsafe=unsafe,guarded=safe,orthogonal=q.tolist(),symmetric=matrix,
                identical_contrast=selected.tolist(),identical_gap_no_sharing=unshared)


def knapsack(g):
    cost=RNG.lognormal(0,2,size=g)
    cost[0]=0
    cap=1/root(g,EPS)-1
    z=np.zeros(g)
    left=1.
    y=0.
    for i in np.argsort(cost):
        if cost[i]*cap<=left:
            z[i]=cap
            left-=cap*cost[i]
        else:
            y=1/cost[i]
            z[i]=left*y
            break
    u=np.maximum(0,1-y*cost)
    dual=y+cap*u.sum()
    r=np.sqrt(cost[:,None])
    check(float(cost @ z)<=1+1e-12 and np.all(cost*y+u>=1-1e-12),"Primal or dual infeasible")
    check(abs(z.sum()-dual)<1e-11,"Packing gap")
    objective=gap(r,weights(np.minimum(1,(1+z)*root(g,EPS))))
    check(objective<=EPS+1e-10,"Rank-one allocation")
    return dict(squared_norm=cost.tolist(),limit=cap,packing=z.tolist(),dual_price=y,
                dual_slack=u.tolist(),dual=float(dual),primal=float(z.sum()),gap=objective)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    opts=cli.parse_args()
    start=perf_counter(),process_time()
    cases=[envelope_trial(g,m,i) for g in (2,3,4,7) for m in (1,2,5,8) for i in range(16)]
    tests=negative()
    tests["tie"]=tied_permutation()
    packing=[knapsack(g) for g in (2,3,5,8) for _ in range(16)]
    info=dict(seed=30217,epsilon=EPS,cases=cases,controls=tests,knapsack=packing,
              cpu_s=process_time()-start[1],wall_s=perf_counter()-start[0])
    with opts.output.open("x") as f:
        json.dump(info,f,indent=2,allow_nan=False)
        f.write("\n")
    print(len(cases),len(packing),tests)
    print("Largest witness discrepancy",max(i["attainment_error"] for i in cases))
    print("Largest realized gap",max(i["selected_gap"] for i in cases))
