"""Time atomic checkpoint replacement using archived and generated run states."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
from statistics import median
import sys
import tempfile
from time import process_time_ns, perf_counter_ns
import tracemalloc
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
EVAL=HERE.parent
sys.path[:0]=[str(EVAL.parent),str(EVAL/"lineage-cost")]
import xfactor
import worker

ARCHIVES={
    "paper-transfer":"3b5c2ff80daf0deb14dd4b87e34f719e2d00bbe1ddf78a936d8b02924bf2f1aa",
    "confirmation":"a6d568aa81d53542663d045a0f72c5bac31365e86cba32e913e9a55fddc3e00e",
    "replication":"9b6a0cc4ba279013c2ce6910186ca182c8fedac46baea4e2ba4ea3962bff8c93",
}
WRITERS=("indented","stream","buffer","chunked")
SAMPLES=("archived","chain","field")
FIELD=[
    "536a44140008549446908034d878622b2673add41855f4b70d598576b070d826",
    "2d9560a19d59aa7e5a14bba5ae4bb84f585b483983d4b3f2984795d55a2b3819",
    "c5af13aee32033d129384c876f2762135d1fba85a9b5b86c2b1cb2ff1b22b4e8",
    "ad9886937060a121275aa91ed0ef33962efb99a261b11d5d0597aa67dc2b2bc1",
    "653aff6ef351a1033fa08d4ed08a2556f0c0fc555a50a798bba0c9d28ca33efc",
]


def require(ok,detail):
    if not ok:
        raise ValueError(detail)


def inputs(root):
    items=[]
    for study,expected in ARCHIVES.items():
        path=EVAL/study/"observations.zip"
        require(sha256(path.read_bytes()).hexdigest()==expected,"Changed input")
        with ZipFile(path) as source:
            for name in sorted(source.namelist()):
                if name.endswith("/state.json"):
                    items.append(xfactor.decode_object(source.read(name)))
    require(len(items)==59,"Missing state")
    worker.lineage=xfactor.lineage
    chain=worker.make(root,1200)
    chain["cwd"]="<desk>"
    chain["config"]["verifier"][0]="python3"
    documents=sorted((EVAL/"new-field-trial/records").glob("*/*/*/state.json"))
    require([sha256(d.read_bytes()).hexdigest() for d in documents]==FIELD,"Field snapshots changed")
    return {"archived":items,"chain":[chain],"field":[xfactor.read_record(d) for d in documents]}


def write(path,obj,label):
    if label=="chunked":
        xfactor.save(path,obj)
        return
    # Match the original temporary file, two barriers and single replacement.
    # Encoding is the only change between profiles.
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False,mode="w",encoding="utf-8") as out:
        try:
            if label=="buffer":
                out.write(json.dumps(obj,ensure_ascii=False,separators=(",",":"),allow_nan=False))
            else:
                small=label=="stream"
                json.dump(obj,out,ensure_ascii=False,indent=None if small else 2,
                          separators=(",",":") if small else None,allow_nan=False)
            out.flush()
            os.fsync(out.fileno())
        except BaseException:
            Path(out.name).unlink(missing_ok=True)
            raise
    os.replace(out.name,path)
    fd=os.open(path.parent,os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def point(path,values,method):
    data=sha256()
    size=cpu=wall=0
    for item in values:
        t,c=perf_counter_ns(),process_time_ns()
        write(path,item,method)
        cpu+=process_time_ns()-c
        wall+=perf_counter_ns()-t
        raw=path.read_bytes()
        require(xfactor.same_json(item,xfactor.read_record(path)),"Changed JSON after save")
        require(not (path.stat().st_mode & 0o077),"Checkpoint readable by other users")
        data.update(sha256(raw).digest())
        size+=len(raw)
    return dict(size=size,digest=data.hexdigest(),count=len(values),cpu_ns=cpu,wall_ns=wall)


def order():
    for block in range(len(WRITERS)):
        labels=[WRITERS[(block+i)%4] for i in (0,1,3,2)]
        for sample in SAMPLES:
            for method in labels:
                yield block,sample,method


def collect(dest):
    with tempfile.TemporaryDirectory() as directory:
        root=Path(directory)
        states=inputs(root)
        path=root/"state.json"
        path.write_bytes(b"{}")
        peaks={}
        for sample,values in states.items():
            largest=max(values,key=lambda a:len(xfactor.canonical_json(a)))
            for method in WRITERS:
                tracemalloc.start()
                write(path,largest,method)
                peaks[sample,method]=tracemalloc.get_traced_memory()[1]
                tracemalloc.stop()
        with dest.open("x") as output:
            for block,sample,method in order():
                result=point(path,states[sample],method)
                row=dict(block=block,sample=sample,method=method,
                         peak_python=peaks[sample,method],**result)
                print(json.dumps(row,sort_keys=True),file=output,flush=True)
                print(block,sample,method,result["size"],flush=True)


def report(path):
    raw=path.read_bytes()
    if path==HERE/"observations.jsonl":
        require(sha256(raw).hexdigest()=="07ed5bc4f60e569adf27f1b2671d67a0619c13b2fc624bf818a355aeb541b0c9",
                "Changed historical measurements")
    rows=[json.loads(line) for line in raw.splitlines()]
    for r,key in zip(rows,order(),strict=True):
        require(tuple(r[k] for k in ("block","sample","method"))==key,"Missing or reordered comparison")
        require(all(type(r[k]) is int and r[k]>0 for k in ("cpu_ns","wall_ns","peak_python")),"Invalid cost")
    with tempfile.TemporaryDirectory() as folder:
        root=Path(folder)
        states=inputs(root)
        for sample in SAMPLES:
            values=states[sample]
            print(sample,len(values),"records. Bytes, CPU ms, wall ms, largest traced Python allocation peak")
            for method in WRITERS:
                selected=[r for r in rows if r["sample"]==sample and r["method"]==method]
                size,h=0,sha256()
                for obj in values:
                    raw=json.dumps(obj,indent=2 if method=="indented" else None,ensure_ascii=False,
                                   separators=None if method=="indented" else (",",":"),allow_nan=False).encode()
                    h.update(sha256(raw).digest())
                    size+=len(raw)
                require(all(r["digest"]==h.hexdigest() and r["size"]==size and r["count"]==len(values)
                            for r in selected),"Wrong bytes or number of replacements")
                require(len({r["peak_python"] for r in selected})==1,"Peak was measured separately")
                print(method,size,*(round(median(r[k] for r in selected)/1e6,2) for k in ("cpu_ns","wall_ns")),
                      selected[0]["peak_python"])


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--measure",type=Path)
    args=cli.parse_args()
    if args.measure:
        collect(args.measure)
    report(args.measure or HERE/"observations.jsonl")
