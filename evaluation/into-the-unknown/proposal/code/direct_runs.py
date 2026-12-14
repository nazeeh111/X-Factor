"""Evaluate minimum sharing from stored row Grams, without training or image access."""
import argparse
import json
from pathlib import Path
from time import perf_counter,process_time
import numpy as np

from channel import contrast
from directed import minimize, require, sym
from envelope import bounded


def design(gram):
    # A right unitary does not change any of the three objectives.
    s,u=np.linalg.eigh(sym(gram))
    require(np.min(s)>-1e-8,"Row Gram is indefinite")
    return u*np.sqrt(s.clip(0))[...,None,:]


def run(gram):
    x=design(gram)
    begin=perf_counter(),process_time()
    w,mu,width,steps=minimize(x,2.2)
    elapsed=dict(wall_s=perf_counter()-begin[0],cpu_s=process_time()-begin[1])
    share=1-np.trace(w,axis1=-2,axis2=-1)/3
    batch=x[:,:,None,:,:]
    start=perf_counter(),process_time()
    common=(1-contrast(batch,2.2))*2/3
    baseline=dict(wall_s=perf_counter()-start[0],cpu_s=process_time()-start[1])
    start=perf_counter(),process_time()
    chosen,_=bounded(batch,2.2)
    envelope=(1-chosen.mean(axis=-1))*2/3
    previous=dict(wall_s=perf_counter()-start[0],cpu_s=process_time()-start[1])
    low=share-width
    require((low<=np.minimum(common,envelope)+1e-9).all(),"Competing allocations contradict dual")
    stats=dict(bins=share.size, identity=int((mu==0).sum()), max_width=float(width.max()),
               max_steps=int(steps.max()), sum_steps=int(steps.sum()), mean_width=float(width.mean()),
               upper=float(share.mean()), lower=float(low.mean()), symmetric=float(common.mean()),
               envelope=float(envelope.mean()),
               better_common=int((share<common-1e-8).sum()),better_envelope=int((share<envelope-1e-8).sum()),
               directed_time=elapsed,common_time=baseline,envelope_time=previous)
    return stats,w,mu


def main(data,target):
    with np.load(data/"grams.npz",allow_pickle=False) as f:
        grams=f["grams"]
    require(grams.shape==(30,32,17,3,3),"Incomplete probes")
    coefficients=[]
    penalties=[]
    target.mkdir()
    with (target/"design.jsonl").open("x") as f:
        for n,gram in enumerate(grams):
            row,w,mu=run(gram)
            print(json.dumps(dict(index=n,**row),allow_nan=False,sort_keys=True),file=f,flush=True)
            print(n,row["identity"],row["lower"],row["upper"],row["symmetric"],row["envelope"],flush=True)
            coefficients.append(w)
            penalties.append(mu)
    np.savez_compressed(target/"witness.npz",mass=np.stack(coefficients),mu=np.stack(penalties))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data",type=Path)
    cli.add_argument("target",type=Path)
    args=cli.parse_args()
    main(args.data,args.target)
