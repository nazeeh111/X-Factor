"""Run the two-row allocation comparison with frozen dictionary holdouts.

The code solves for test coefficients anew at each fixed final dictionary.
Both seeds, both representations and all controls are retained.
"""
import argparse
from pathlib import Path

from experiment import DEFAULT, perform, log_json
from panels import check_holdout


def plans():
    for seed in (3209,8263):
        for layout in ("scalar","vector"):
            yield f"{layout}-{seed}",layout,seed,False
            if seed==3209:
                yield f"exchange-{layout}-{seed}",layout,seed,True


def run(folder, label, layout, seed, exchange):
    methods=[("minimal",{},None)]
    if not exchange:
        methods=[("cns",{},"cns"),("stable",{},None),*methods]
    record=perform(label,layout,methods,k=2,n=32,m=8,length=250,seed=seed,
                   channels=2 if layout=="scalar" else 3, source="mir", destination=folder,
                   exchange=exchange)
    path=folder/label
    held=check_holdout(path,tuple(record["records"]))
    log_json(path/"holdout.json.gz",held)
    print(label, "test", {k:v["last"] for k,v in held["runs"].items()},flush=True)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output",type=Path,default=DEFAULT/"pairs")
    cli.add_argument("--only",choices=[r[0] for r in plans()])
    args=cli.parse_args()
    for case in plans():
        if not args.only or case[0]==args.only:
            run(args.output,*case)
