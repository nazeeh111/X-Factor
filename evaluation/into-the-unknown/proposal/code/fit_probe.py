"""Check the actual assignments, local factors and inverse responses in training."""
from argparse import ArgumentParser
import json
from pathlib import Path

import numpy as np

from audit import need
from direct_verify import check
from directed import minimize
from experiment import DEFAULT
from fit_runs import SEEDS
from operators import Update
from real_bins import adjoint, probe, STEPS, symmetry, trial


class DirectedProbe(Update):
    def partition(self,x):
        blocks=list(super().partition(x))
        if self.iteration in STEPS:
            need(self.group==[(0,2,4),(1,3,5)] and len(blocks)==6,"Channel ordering")
            share=common=0.
            for i,group in enumerate(self.group):
                code=np.take(x,group,axis=3)[:,:,0]
                target=np.take(self.s,group,axis=3)[:,:,:,:,0].swapaxes(2,3)
                copies=[(a[:,:,0],b[:,:,:,:,0].swapaxes(2,3)) for a,b in blocks[3*i:3*i+3]]
                spec=probe(code,target,copies,self.sigma)
                weights,mu,gap,_=minimize(code,self.sigma)
                raw=weights.copy()
                for col in (0,-1):
                    # Conjugate rows k and -k must have the same real weights.
                    for k in range(1,len(code)//2):
                        weights[k,col]=weights[-k,col]=(weights[k,col]+weights[-k,col])/2
                need(symmetry(weights)<1e-13,"Mass symmetry")
                factors=np.concatenate((code,target),axis=-1)
                expected=factors[:,:,None]*np.sqrt(weights)[...,None]
                observed=np.stack([np.concatenate(c,axis=-1) for c in copies],axis=2)
                error=float(np.max(abs(expected-observed)/(1+abs(expected))))
                need(error<1e-12,"Applied data or signs")
                gram=(code@adjoint(code)).reshape(-1,3,3)
                low,high,uniform,achieved=check(gram,weights.reshape(-1,3,3),mu.ravel(),self.sigma,.125)
                share+=high.mean()
                common+=uniform.mean()
                dual_error=float(np.max(abs((high-low)-gap.ravel())))
                need(dual_error<1e-7 and abs(achieved.max()-spec["max_gap"])<1e-9,"Response or bound")
                self.probes.append(dict(step=self.iteration,group=list(group),**spec,
                    identity=int((mu==0).sum()),share=float(high.mean()),common=float(uniform.mean()),
                    max_width=float((high-low).max()),max_change=float(np.max(abs(raw-weights))),
                    dual_error=dual_error,element_error=error))
            # Inside partition() the accumulators still contain sums. Update
            # normalizes them after consuming this generator.
            need(self.stats["pairs"]==2 and abs(share-self.stats["share"])<1e-10 and
                 abs(common-self.stats["same_codes_common"])<1e-9,"Aggregate sharing")
        yield from blocks


def repeat(folder,output,seeds=SEEDS):
    with output.open("x") as out:
        for seed in seeds:
            print("Replaying",seed,flush=True)
            row=trial(folder,f"fit/color-{seed}","channel-directed",DirectedProbe)
            print(json.dumps(row,allow_nan=False,sort_keys=True),file=out,flush=True)
            print(seed,max(p["max_width"] for p in row["probes"]),flush=True)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    cli.add_argument("--logs",type=Path,default=DEFAULT)
    cli.add_argument("--seeds",type=int,nargs="+",choices=SEEDS,default=SEEDS)
    args=cli.parse_args()
    repeat(args.logs,args.output,args.seeds)
