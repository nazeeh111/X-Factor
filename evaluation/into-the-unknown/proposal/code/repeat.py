"""Recompute one or all preregistered comparisons in a new workspace.

Use provision.py first. Never point this at the archive. The initial
interrupted logging case is audited from the archive only. The repaired
case has a separate name and is always included in a complete run.
"""
from argparse import ArgumentParser
import json
import os
from pathlib import Path
import subprocess
import sys

CODE = Path(__file__).resolve().parent
ROOT = CODE.parents[1]
LOGS = CODE.parent/"logs"


def recompute(selected, complete):
    import audit
    from channel_runs import training, cyclic, selection
    from continue_runs import extensions
    from experiment import series, perform
    import panels
    import pair_runs

    cases={}
    for group in ("gray","color","split"):
        for item in series(group):
            cases[item["name"]]=item
    for group,n in (("gray",500),("photos",250),("color",500),("color-mir",250),
                    ("color-mir",500),("extensions",250)):
        for item in extensions(group,n):
            cases[item["name"]]=item
    paired={"pairs/"+item[0]:item for item in pair_runs.plans()}
    available={item[0]:item for item in audit.required(repair=False) if item[0]!="channels-345"}
    for name,_,seed,k,n,m,steps,_ in available.values():
        if name.startswith("size-"):
            cases[name]=dict(name=name,layout=name.split("-")[2],k=k,n=n,m=m,length=steps,
                             methods=[("pgm",{},"pgm")],seed=seed,source="mir")
    order={("panels/"+p["name"]):i for i,p in enumerate(panels.inputs())}
    if complete:
        selected=list(available)
    elif not selected:
        selected=["gray-345","mix-vector","collapse-mir-250","panels/p-915-2-3-natural-scalar"]
    if not set(selected)<=available.keys() or len(set(selected))!=len(selected):
        raise ValueError("Choose distinct registered successful trial names, see --list")
    for label in list(selected):
        if label.startswith(("groups/cyclic-","envelopes/cyclic-")):
            parent=label.replace("cyclic-","channels-")
            if parent not in selected:
                selected.append(parent)
    chosen=[a for key,a in available.items() if key in selected]
    for item in chosen:
        if (LOGS/item[0]).exists():
            raise FileExistsError(LOGS/item[0])
    LOGS.mkdir(exist_ok=True)
    for item in chosen:
        name=item[0]
        if name in cases:
            perform(**cases[name],destination=LOGS)
        elif name.startswith("fit/"):
            from fit_runs import run
            run(LOGS/"fit",item[2])
        elif name in paired:
            pair_runs.run(LOGS/"pairs",*paired[name])
        elif name in order:
            i=order[name]
            panels.run(LOGS/"panels",i,i+1,"both")
        elif name.startswith("envelopes/channels-"):
            selection(item[2],LOGS/"envelopes")
        elif name.startswith("envelopes/cyclic-"):
            cyclic(item[2],LOGS/"envelopes")
        elif name.startswith("groups/channels-"):
            training(item[2],LOGS/"groups")
        elif name.startswith("groups/cyclic-"):
            cyclic(item[2],LOGS/"groups")
        else:
            raise ValueError("No implementation for "+name)
    data=audit.validate(LOGS,chosen)
    for name,record in data.items():
        if name.startswith(("groups/cyclic","envelopes/cyclic")):
            continue
        for method,delta in record["comparisons"].items():
            audit.need(max(delta.values())<=1e-3,f"{name} {method} reference mismatch")
    print(json.dumps(audit.count(data),indent=2),flush=True)


def directed():
    from check_directed import run
    from direct_verify import verify
    from experiment import log_json
    folder=LOGS/"directed"
    subprocess.run([sys.executable,"-B",CODE/"direct_data.py",folder,"--rows"],check=True)
    subprocess.run([sys.executable,"-B",CODE/"direct_runs.py",folder,folder/"results"],check=True)
    log_json(folder/"check_directed.json.gz",run())
    output=folder/"results/check.json"
    output.write_text(json.dumps(verify(folder),indent=2,allow_nan=False)+"\n")


def main():
    cli=ArgumentParser(description=__doc__)
    group=cli.add_mutually_exclusive_group()
    group.add_argument("--all",action="store_true")
    group.add_argument("--fit",action="store_true",help="Five training comparisons and inverse probes")
    group.add_argument("--pairs",action="store_true",help="Two-row experiments and row exchanges")
    group.add_argument("--directed",action="store_true",help="Envelope runs and full matrix witnesses")
    group.add_argument("--envelopes",action="store_true",help="Three paired whole-channel runs and cyclic 6102")
    group.add_argument("--list",action="store_true")
    group.add_argument("--only",action="append")
    group.add_argument("--controls",action="store_true",help="Run dense and channel checks only")
    args=cli.parse_args()
    if args.envelopes or args.directed:
        args.only=["groups/channels-345","groups/channels-2217",
                   "envelopes/channels-345","envelopes/channels-2217","envelopes/cyclic-6102"]
    if args.pairs or args.fit:
        from audit import required
        args.only=[r[0] for r in required() if r[0].startswith("fit/" if args.fit else "pairs/")]
    if args.list:
        from audit import required
        print(*(x[0] for x in required(repair=False) if x[0]!="channels-345"),sep="\n")
        return
    modules=[ROOT/"code"/folder for folder in ("sporco","filetype","compat")]
    if not all(p.is_dir() for p in modules):
        raise SystemExit("Prepare a fresh workspace first with provision.py")
    paths=[str(p) for p in modules]
    os.environ.update(PYTHONPATH=os.pathsep.join(paths),OMP_NUM_THREADS="1",
                      PYTHONNOUSERSITE="1",OPENBLAS_NUM_THREADS="1",VECLIB_MAXIMUM_THREADS="1",
                      MPLBACKEND="Agg",MPLCONFIGDIR=str(ROOT/".cache"/"mpl"))
    sys.path[1:1]=paths
    helpers=[("controls","controls-initial"),("check_channel","check_channel"),
             ("check_envelope","check_envelope"), ("check_pair","check_pair")]
    if not args.controls:
        recompute(args.only,args.all)
        if args.directed or args.all:
            directed()
        if args.fit or args.all:
            from fit_probe import repeat
            repeat(LOGS,LOGS/"fit/probes.jsonl")
        if not args.only:
            helpers.append(("conditioning","conditioning"))
            if args.all:
                subprocess.run([sys.executable,"-B",CODE/"real_bins.py",LOGS/"bins.jsonl"],check=True)
        else:
            helpers=[]
    LOGS.mkdir(exist_ok=True)
    for program,tag in helpers:
        subprocess.run([sys.executable,"-B",CODE/(program+".py"),LOGS/(tag+".json")],check=True)


if __name__=="__main__":
    main()
