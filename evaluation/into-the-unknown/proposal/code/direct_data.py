"""Repeat registered color trajectories, retaining only Gram matrices for local design."""
import argparse
import json
from pathlib import Path
from time import perf_counter, process_time

import numpy as np

from audit import read, need
from experiment import DEFAULT, LOSS, coder
from operators import Update, initial
from samples import digest, problem
from real_bins import STEPS


class Measured(Update):
    def partition(self,x):
        if self.step in STEPS:
            for group in self.group:
                code=np.take(x,group,axis=3)[:,:,0]
                # No pixel arrays or entire training trajectory in the released fixture.
                gram=code@code.swapaxes(-1,-2).conj()
                self.record.append((self.step, list(group), digest(code), gram))
        yield from super().partition(x)


def observe(folder, seed):
    begin=perf_counter(),process_time()
    label=f"envelopes/channels-{seed}"
    source=read(folder/label/"records.json.gz")
    method="channel-envelope"
    ref=source["records"][method]
    s,d0,meta=problem("scalar",2,32,8,seed,channels=3,source="mir")
    need(meta==source["data"],"Input mismatch")
    solver=Measured(d0,s,LOSS[method],2.2)
    solver.record=[]
    sparse=coder(initial(d0,s.shape[:2]).reshape(d0.shape),s,3.,0.)
    for step in range(1,251):
        sparse.solve()
        x=sparse.getcoef()
        solver.step=step
        d=solver(x)
        sparse.setdict(d)
        need(solver.stats==ref["group_stats"][step-1],"Different trajectory")
    need(digest(d)==ref["summary"]["dictionary_sha256"] and
         digest(x)==ref["summary"]["coefficient_sha256"],"Endpoint")
    records=[]
    matrices=[]
    for step,group,code,gram in solver.record:
        records.append(dict(step=step,group=group,code=code,gram=digest(gram)))
        matrices.append(gram)
    info=dict(run=label, dictionary=digest(d),coefficient=digest(x),probes=records,
              wall_s=perf_counter()-begin[0],cpu_s=process_time()-begin[1])
    return info,matrices


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--logs",type=Path,default=DEFAULT)
    args=parser.parse_args()
    args.output.mkdir()
    meta=[]
    arrays=[]
    for seed in (345,2217,6102):
        info,matrices=observe(args.logs,seed)
        meta.append(info)
        arrays.extend(matrices)
        print(seed,len(matrices),info["cpu_s"],flush=True)
    np.savez_compressed(args.output/"grams.npz",grams=np.stack(arrays))
    (args.output/"data.json").write_text(json.dumps(meta,indent=2,sort_keys=True)+"\n")
