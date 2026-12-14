"""Compare every decoded number on a second platform. Preserve the original grade."""
import argparse
import json
import platform
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from replay import digest, require, outputs, score, rerun, INPUTS, RELEASE


def difference(x,y,path=()):
    if type(x) is not type(y):
        raise ValueError(f"Numeric type changed at {path}")
    if isinstance(x,list):
        for i,(a,b) in enumerate(zip(x,y,strict=True)):
            yield from difference(a,b,(*path,i))
    elif isinstance(x,dict):
        require(x.keys()==y.keys(), "Different fields")
        for key in sorted(x):
            yield from difference(x[key],y[key],(*path,key))
    elif x!=y:
        require(type(x) is float, "An exact quantity changed")
        yield [list(path),y]


def inventory(lines):
    records={}
    for line in lines:
        row=json.loads(line)
        key=row["uid"],row["variant"]
        require(key not in records,"Duplicate rerun")
        records[key]=row
    return records


def check(file):
    manifest=(HERE/"release.json").read_bytes()
    require(digest(manifest)==RELEASE,"Different release")
    auth=json.loads(manifest)
    data=(HERE/"observations.json").read_bytes()
    original=(HERE/"reproduction.jsonl").read_bytes()
    require(digest(data)==auth["observations.json"] and digest(original)==auth["reproduction.jsonl"],
            "Different host evidence")
    meta=json.loads(data)
    tasks={r["cohort"]+"-"+r["plan"]["id"]:r["plan"]["task"] for r in meta["trials"]}
    exact=inventory(original.splitlines())
    second=inventory(file.read_bytes().splitlines())
    require(exact.keys()==second.keys() and len(second)==132 and
            all((uid,k) in exact for uid in tasks for k in INPUTS),"Missing program or input")
    changed=[]
    summary={}
    for key in sorted(exact):
        a,b=exact[key],second[key]
        uid,v=key
        require(all(a[k]==b[k] for k in ("solver_sha256","input_sha256","exit","changed")),
                f"Status, answer source or data changed for {key}")
        old,new=outputs(a),outputs(b)
        x,y=rerun.decode(old),rerun.decode(new)
        require(x and y,"Expected a readable complete numerical answer")
        differences=list(difference(x,y))
        if differences:
            changed.append([uid,v,differences])
        task=tasks[uid]
        saved=score(task,v,old)
        current=score(task,v,new)
        require(saved==current, f"Rubric changed on {uid}/{v}")
        group=summary.setdefault(uid.split("-")[0]+"/"+task,[0,0,0])
        group[0]+=1
        group[1]+=bool(differences)
        group[2]+=len(differences)
    print("Per cohort and task [outputs, inexact outputs, changed entries]",summary)
    print("Rerun CPU and summed elapsed seconds",*(sum(row[k] for row in second.values()) for k in ("cpu_s","wall_s")))
    return changed


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("measurements",type=Path)
    cli.add_argument("--reference",type=Path,help="Require exact agreement with a reviewed second platform")
    args=cli.parse_args()
    print("Platform",platform.system(),platform.machine(),platform.python_version(),platform.libc_ver())
    changes=check(args.measurements)
    for entry in changes:
        print("Changed numbers",json.dumps(entry,separators=(",",":"),allow_nan=False))
    reference=json.loads(args.reference.read_bytes()) if args.reference else []
    require(rerun.identical(changes,reference),"Unreviewed numerical change, see changed numbers above")
