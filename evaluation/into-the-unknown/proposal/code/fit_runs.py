"""Evaluate all five registered draws, preserving every completed endpoint."""
from argparse import ArgumentParser
from pathlib import Path

from experiment import perform, log_json, DEFAULT
from panels import check_holdout

SEEDS=(345,2217,6102,4703,9281)
METHODS=("cns","channel-matrix","channel-envelope","channel-directed")


def run(folder,seed):
    i=SEEDS.index(seed)%len(METHODS)
    methods=[(label,{},"cns" if label=="cns" else None) for label in METHODS[i:]+METHODS[:i]]
    name=f"color-{seed}"
    record=perform(name,"scalar",methods,k=2,n=32,m=8,length=250,seed=seed,channels=3,
                   source="mir",destination=folder)
    path=folder/name
    held=check_holdout(path,tuple(record["records"]))
    log_json(path/"holdout.json.gz",held)
    print(name,"test",{k:v["last"] for k,v in held["runs"].items()},flush=True)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--output",type=Path,default=DEFAULT/"fit")
    cli.add_argument("--only",type=int,choices=SEEDS)
    args=cli.parse_args()
    for seed in (SEEDS if args.only is None else (args.only,)):
        run(args.output,seed)
