"""Channel sensitivity and out-of-source sparse coding. See generalization.md."""
import argparse
import gzip
from itertools import product
import json
from pathlib import Path
from time import process_time, perf_counter

import numpy as np
from sporco import signal

from experiment import LAMBDA, DEFAULT, perform, log_json, checked, coder, criterion, SPACE
from samples import digest, PINS, photo
from operators import freq
from controls import spatial


METHODS = ("pgm","cns","constant","spectrum","permuted","stable","half")
SOURCE = "barbara.png"
CROPS = [(37,39),(170,200),(253,358),(420,180)]


def inputs():
    for seed,c,k,correlation in product((915,1739),(2,3),(3,6),("natural","decorrelate","copy")):
        for layout in ("vector","scalar"):
            name = f"p-{seed}-{c}-{k}-{correlation}-{layout}"
            yield dict(name=name, layout=layout, seed=seed, k=k, channels=c, correlation=correlation,
                       n=16, m=8, length=100, source="mir", methods=[(m,{},None) for m in METHODS])


def held_out(c):
    raw = photo(SOURCE)
    values = np.stack([raw[x:x+16,y:y+16,:c] for x,y in CROPS],axis=-1).astype(float)/255
    _, high = signal.tikhonov_filter(values,5,16)
    checked(high.shape==(16,16,c,4),"Wrong crop or channel set")
    return high


def dual_value(d, x, target):
    size = target.shape[:2]
    D = np.fft.rfftn(d, s=size, axes=SPACE)
    pred = spatial(np.sum(D * freq(x), axis=-1), size)
    y = target.reshape(pred.shape)
    residual = y - pred
    # Use one feasible scaling across all images. In the scalar model channels
    # are independent batches, so only sum over channels for a vector atom.
    def transpose(r):
        ans = D.conj()*freq(r)[...,None]
        if D.shape[2] != 1:
            ans = np.sum(ans,axis=2,keepdims=True)
        return spatial(ans,size)
    adj = transpose(residual)
    checked(adj.shape==x.shape and abs(np.sum(adj*x)-np.sum(pred*residual)) < 1e-8,
            "Adjoint shape or inner product failed")
    maximum = float(np.max(abs(adj)))
    feasible = residual / max(1.,maximum/LAMBDA)
    bound = float(np.sum(y*feasible-.5*feasible**2))
    checked(np.max(abs(transpose(feasible))) <= LAMBDA+1e-12,"Dual point infeasible")
    return bound,maximum


def check_holdout(directory, methods=METHODS):
    original = json.loads(gzip.decompress((directory/"records.json.gz").read_bytes()))
    meta = original["data"]
    checked(not any(x["photo"]==SOURCE for x in meta["images"]), "Training/test collision")
    s = held_out(meta["channels"])
    result = dict(dataset=SOURCE, sha256=PINS[SOURCE], input=digest(s), crops=CROPS,
                  lambda_l1=LAMBDA, rho=2.2, iterations=60, initial=float(np.sum(s**2)/2), runs={})
    with np.load(directory/"dictionaries.npz",allow_pickle=False) as arrays:
        for method in methods:
            start = perf_counter(),process_time()
            d = arrays[method]
            checked(digest(d)==original["records"][method]["summary"]["dictionary_sha256"],
                    "Different trained filters")
            shape = d.shape[:2]+((d.shape[2],) if d.shape[2]>1 else ())+(d.shape[-1],)
            solver = coder(d.reshape(shape),s,2.2,0.)
            trace = []
            for i in range(60):
                solver.solve()
                x = solver.getcoef()
                trace.append(criterion(d,x,s)[0])
            lower, peak = dual_value(d,x,s)
            loss = trace[-1]
            rel = (loss-lower)/loss
            checked(loss>0 and rel>=-1e-10 and np.isfinite(rel), "Unreliable bound")
            result["runs"][method] = dict(trajectory=trace, last=loss, dual=lower, peak=peak,
                        relative_gap=rel, coefficient_sha256=digest(x), wall_s=perf_counter()-start[0],
                        cpu_s=process_time()-start[1])
    return result


def run(root, start, stop, mode):
    for index, case in enumerate(inputs()):
        if not start <= index < stop:
            continue
        directory=root/case["name"]
        if mode in ("train","both"):
            record = perform(**case, destination=root)
            if set(record["records"]) != set(METHODS):
                raise ValueError("An arm failed")
        if mode in ("test","both"):
            out = directory/"holdout.json.gz"
            if out.exists():
                raise FileExistsError(out)
            result = check_holdout(directory)
            log_json(out,result)
            print(index, "holdout", {name:round(v["last"],6) for name,v in result["runs"].items()}, flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--start",type=int,default=0)
    cli.add_argument("--stop",type=int,default=48)
    cli.add_argument("--mode",choices=("train","test","both"),default="both")
    cli.add_argument("--output",type=Path,default=DEFAULT/"panels")
    args = cli.parse_args()
    if not 0 <= args.start < args.stop <= 48:
        cli.error("Choose a half-open subrange of [0,48)")
    run(args.output,args.start,args.stop,args.mode)
