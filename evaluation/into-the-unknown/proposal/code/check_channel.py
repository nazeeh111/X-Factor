"""Test the compressed threshold against an independent M-filter calculation."""
import argparse
from itertools import permutations
import json
from pathlib import Path
from time import perf_counter, process_time

import numpy as np

from channel import contrast, copies
from experiment import LOSS, checked
from operators import Update, capped_share

GEN = np.random.default_rng(854)
rand = GEN.standard_normal


def dense_test():
    results = []
    for g in (2,3,4,5):
        for m in (1,3,7):
            for style in ("zero","real","complex","duplicate","singular"):
                rows = rand((g,m)) + 1j*rand((g,m))
                if style == "zero":
                    rows[:] = 0
                if style == "real":
                    rows = rows.real
                if style == "duplicate":
                    rows[:] = rows[0]
                if style == "singular":
                    rows[-1] = rows[0]
                x = rows.reshape(1,1,1,g,m)
                sigma = float(GEN.uniform(.3,2))
                eye = np.eye(m)
                gr = np.stack([np.outer(u.conj(),u) for u in rows])
                center = gr.mean(axis=0)
                # Cholesky gives the same spectrum by unitary conjugation.
                ch = np.linalg.cholesky(sigma*eye+center)

                def gap(t):
                    mats = sigma*eye + t*gr + (1-t)*center
                    mean = np.linalg.inv(mats).mean(axis=0)
                    return float(np.linalg.eigvalsh(ch.conj().T @ mean @ ch - eye)[-1])

                for eps in (0.01,0.125,0.5):
                    t = float(contrast(x,sigma,"matrix",eps)[0,0])
                    simple = float(contrast(x,sigma,"chord",eps)[0,0])
                    a,b = 0.,1.
                    for _ in range(45):
                        mid = (a+b)/2
                        if gap(mid)>eps:
                            b = mid
                        else:
                            a = mid
                    active = t < 1-1e-9
                    violation = gap(t+0.01*(1-t)) if active else None
                    gap_t = gap(t)
                    checked(0 <= simple <= t+2e-10 and 0<t<=1, "Chord or endpoint")
                    checked(abs(t-a)<2e-10 and gap_t<=eps+2e-10 and gap(simple)<=eps+2e-10,
                            "Bisection or feasibility")
                    checked(not active or (violation>eps and abs(gap_t-eps)<2e-10), "Inactive boundary")
                    pair_error = None
                    if g==2:
                        pair_error = float(abs(1-2*capped_share(x,sigma,eps,stable=True)[0][0,0]-t))
                        checked(pair_error<2e-10,"Pair collapse")
                    cdefect = float(np.linalg.norm(gr[0]@gr[1]-gr[1]@gr[0]))
                    results.append(dict(g=g,m=m,rows=style,sigma=sigma,epsilon=eps,t=t,chord=simple,
                                        reference=a,active=active,gap=gap_t,overshoot=violation,
                                        pair_difference=pair_error,raw_commutator_norm=cdefect))
    checked(any(r["active"] and r["raw_commutator_norm"]>1e-3 and r["g"]==3 for r in results),
            "Missing noncommuting case")
    return results


def timing():
    rows = []
    for g in (2,3,4,5):
        x=rand((12,8,1,g,8))+1j*rand((12,8,1,g,8))
        s=rand((12,8,1,g,1))+1j*rand((12,8,1,g,1))
        for name in ("matrix","chord"):
            start = perf_counter(),process_time()
            for _ in range(4):
                t=contrast(x,2.2,name)
            elapsed = (perf_counter()-start[0])/4,(process_time()-start[1])/4
            # Averaged local objectives sum to the original residual squared.
            d=rand((12,8,1,1,8))
            def loss(a,b):
                return float(np.sum(abs(np.sum(a*d,axis=-1,keepdims=True)-b)**2))
            rel = abs(sum(loss(a,b) for a,b in copies(x,s,t))/loss(x,s)-1)
            checked(rel < 1e-12,"Total fidelity changed")
            rows.append(dict(method=name,g=g,mean_wall_s=elapsed[0],mean_cpu_s=elapsed[1],
                             loss_error=rel,mean_off_diagonal=float(np.mean((1-t)*(1-1/g)))))
    return rows


def equivariance():
    s=rand((5,6,3,2))
    coeffs=[rand((5,6,3,2,5)) for _ in range(3)]
    d=rand((4,4,5))
    def apply(method,p):
        update = Update(d,s[:,:,p,:],LOSS[method],2.2)
        return np.stack([update(x[:,:,p]) for x in coeffs])
    results={}
    for method in ("channel-matrix","channel-chord","channel-pooled","channel-singleton","stable"):
        original = apply(method,[0,1,2])
        results[method] = [float(np.linalg.norm(apply(method,list(p))-original)/np.linalg.norm(original))
                           for p in permutations(range(3))]
        if method=="stable":
            checked(max(results[method])>1e-4,"No order-sensitive control")
        else:
            checked(max(results[method])<2e-10,"Channel order leaked into the common dictionary")
    return results


def main(out):
    start=perf_counter(),process_time()
    value=dict(seed=854,dense=dense_test(),timing=timing(),order=equivariance())
    value.update(cpu_s=process_time()-start[1],wall_s=perf_counter()-start[0])
    with out.open("x") as f:
        json.dump(value,f,allow_nan=False,indent=2)
        f.write("\n")
    print(len(value["dense"]),"thresholds. Largest direct bisection error",
          max(abs(r["t"]-r["reference"]) for r in value["dense"]))
    print("Permutation controls", {k:max(v) for k,v in value["order"].items()})


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    main(cli.parse_args().output)
