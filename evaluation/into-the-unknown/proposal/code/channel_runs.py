"""Paired training and cyclic reordering of channels for the two registered seeds."""
import argparse
import gzip
import json
from pathlib import Path

import numpy as np

from experiment import DEFAULT, perform, checked, one, settings, deviations, log_json, environment
from samples import problem, digest


def training(seed, dest):
    methods = [("channel-singleton",{},"cns"), ("cns",{},None), ("stable",{},None),
               ("channel-chord",{},None), ("channel-matrix",{},None), ("channel-pooled",{},None)]
    return perform(f"channels-{seed}", "scalar", methods, k=2, n=32, m=8, seed=seed, length=250,
                   source="mir",destination=dest)


def selection(seed, dest):
    # The original data for the first two seeds already have matched references.
    methods = [("channel-envelope",{},None)]
    if seed == 6102:
        methods = [("cns",{},"cns"),("channel-chord",{},None),("channel-matrix",{},None)]+methods
    return perform(f"channels-{seed}", "scalar", methods, k=2, n=32, m=8, seed=seed, length=250,
                   source="mir", destination=dest)


def cyclic(seed, dest, *, envelope_only=False):
    origin=dest/f"channels-{seed}"
    loaded=json.loads(gzip.decompress((origin/"records.json.gz").read_bytes()))
    images,d,params = problem("scalar",2,32,8,seed,source="mir")
    checked(params==loaded["data"],"Input mismatch")
    images=images[:,:,[1,2,0],:]
    root=dest/f"cyclic-{seed}"
    root.mkdir()
    arrays={}
    result = dict(run=root.name, base=origin.name, order=[1,2,0], data=loaded["data"],
                  reordered_sha256=digest(images), software=environment(), records={}, comparisons={})
    with np.load(origin/"dictionaries.npz", allow_pickle=False) as src:
        arrays["initial"]=src["initial"]
        methods=("cns","channel-chord","channel-matrix","channel-envelope") if seed==6102 else (
            "cns","stable","channel-chord","channel-matrix")
        if envelope_only:
            methods=("channel-envelope",)
        for name in methods:
            print("Cyclic",seed,name,"started",flush=True)
            try:
                log,z=one(images,d,name,*settings(name,2,3),250,False)
                arrays[name]=z
                result["records"][name]=log
                result["comparisons"][name]=deviations(log,loaded["records"][name],z,src[name])
                print("Cyclic",seed,name,result["comparisons"][name],flush=True)
            except Exception as exc:
                result.setdefault("errors",[]).append({"label":name,"type":type(exc).__name__,"message":str(exc)[:250]})
                raise
            finally:
                np.savez_compressed(root/"dictionaries.npz",**arrays)
                log_json(root/"records.json.gz",result)


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output",type=Path,default=DEFAULT)
    cli.add_argument("--mode",choices=("training","cyclic","both"),default="both")
    cli.add_argument("--seed",type=int,choices=(345,2217))
    cli.add_argument("--envelope",action="store_true",help="Run the separate minimax allocation checks")
    args=cli.parse_args()
    if args.envelope:
        if args.seed or args.mode!="both":
            cli.error("Envelope uses all three registered seeds")
        dest=args.output/"envelopes"
        for seed in (345,2217,6102):
            selection(seed,dest)
        cyclic(6102,dest)
        raise SystemExit(0)
    for seed in [args.seed] if args.seed else (345,2217):
        if args.mode in ("training","both"):
            training(seed,args.output)
        if args.mode in ("cyclic","both"):
            cyclic(seed,args.output)
