"""Repeat registered color trajectories, saving Gram matrices and optional source coefficients."""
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
                if self.retained is not None:
                    self.retained.append(code.copy())
                gram=code@code.swapaxes(-1,-2).conj()
                self.record.append((self.step, list(group), digest(code), gram))
        yield from super().partition(x)


def observe(folder, seed, retained=None):
    begin=perf_counter(),process_time()
    label=f"envelopes/channels-{seed}"
    source=read(folder/label/"records.json.gz")
    method="channel-envelope"
    ref=source["records"][method]
    s,d0,meta=problem("scalar",2,32,8,seed,channels=3,source="mir")
    need(meta==source["data"],"Input mismatch")
    solver=Measured(d0,s,LOSS[method],2.2)
    solver.record=[]
    solver.retained=retained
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
    parser.add_argument("--rows",action="store_true",help="Also save the exact floating-point rows before rounding Gram products")
    args=parser.parse_args()
    args.output.mkdir()
    meta=[]
    arrays=[]
    retained=[] if args.rows else None
    for seed in (345,2217,6102):
        info,matrices=observe(args.logs,seed,retained)
        meta.append(info)
        arrays.extend(matrices)
        print(seed,len(matrices),info["cpu_s"],flush=True)
    np.savez_compressed(args.output/"grams.npz",grams=np.stack(arrays))
    if retained is not None:
        rows=np.stack(retained)
        need(rows.shape==(30,32,17,3,8) and rows.dtype==np.complex128,"Unexpected rows")
        need(all(rec["code"]==digest(row) for rec,row in
                 zip((r for t in meta for r in t["probes"]),rows,strict=True)),"Source digest")
        np.savez_compressed(args.output/"coefficients.npz",rows=rows)
    (args.output/"data.json").write_text(json.dumps(meta,indent=2,sort_keys=True)+"\n")
