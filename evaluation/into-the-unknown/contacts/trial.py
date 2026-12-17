"""Measure correction costs on a real exact support problem, preserving failed work."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import resource
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
from claims import OBJECTIVE, s, need

METHODS=("selective","complete","fresh")
CONFIG="contact-check.json"


def digest(obj):
    return sha256(json.dumps(obj,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def prepare(work,grid):
    work.mkdir()
    register=s.archive.read(HERE.parent/CONFIG)
    for label in register["evidence_files"]+sum(register["evidence_groups"].values(),[]):
        place=work/label
        place.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(HERE.parent/label,place)
    (work/"contacts/layout.json").write_text(json.dumps(grid)+"\n")
    (work/CONFIG).write_text(json.dumps(register))


def propose(work):
    # Count from the original weights. The verifier separately checks the
    # support and exclusion witnesses before these counts become premises.
    proofs=s.archive.read(work/"contacts/proofs.json.gz")
    stored=s.archive.matrices(work/"proposal/logs/directed/results/witness.npz","mass",3,real=True)
    small={int(k):sum(bool(x) for x in v["split"]) for k,v in proofs.items()}
    dense={k:sum(row.flat[j]>0 for j in (1,2,3,5,6,7)) for k,row in enumerate(stored)}
    return [dict(evidence_group=key,total=sum(bank.values()),
                 edges=sum(v for k,v in bank.items() if k%17 in (0,16)))
            for key,bank in (("mass",dense),("minimum",small))]


def consequences(work,roots):
    # Map the 17 stored columns to the 32 columns in the requested grid.
    grid=s.archive.read(work/"contacts/layout.json")
    limit=s.archive.read(work/"contacts/capacity.json")
    def expand(row):
        return row["total"]+(row["total"]-row["edges"] if grid=="expanded" else 0)
    b,a=map(expand,roots)
    item=dict(grid=grid,needed=a,used=b)
    return [dict(item,evidence_group="layout",reduction=b-a),
            dict(item,evidence_group="capacity",limit=limit,sufficient=a<=limit)]


def run(work,*args,reply=None):
    command=[sys.executable,"-BS",str(ROOT/args[0]),*args[1:]]
    process=subprocess.run(command,cwd=work,text=True,capture_output=True,
                           input=json.dumps(reply) if reply is not None else None)
    if process.returncode:
        raise ValueError("Verification failed in "+args[0]+". "+process.stderr[-700:])
    return json.loads(process.stdout)


def submit(work,packet,certificates,dependencies):
    for item,parents in zip(certificates,dependencies,strict=True):
        reply=dict(request_id=packet["request_id"],claim="Check the proposed link count or capacity.",
                   strategy="Verify the stored spectral calculations and apply the grid convention.",
                   certificate=item)
        if parents:
            reply["depends_on"]=parents
        packet=run(work,"xfactor.py","submit","r","-","--next",reply=reply)
    return run(work,"research","--trace","r")


def rows(trace):
    return [dict(attempt=r["attempt"],state=r["state"],statement=r.get("statement"),
                 assumptions=r.get("assumptions")) for r in trace["findings"]]


def signed(trace):
    return sorted((x["statement"],x["assumptions"]) for x in rows(trace) if x["state"]=="current")


def establish(work,grid):
    prepare(work,grid)
    roots=propose(work)
    packet=run(work,"research","--native",OBJECTIVE,"--config",CONFIG,"--run","r","--steps","8")
    trace=submit(work,packet,roots+consequences(work,roots),[[],[],[1,2],[3]])
    need(len(signed(trace))==4 and trace["remaining"]==4,"Missing initial findings")
    return trace,roots


def clock():
    stat=resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.monotonic(),time.process_time()+stat.ru_utime+stat.ru_stime


def delta(start):
    wall,cpu=clock()
    return dict(cpu_s=cpu-start[1],elapsed_s=wall-start[0])


def trial(root,method,index):
    row=dict(method=method,block=index)
    before=clock()
    try:
        work=root/"original"
        trace,certificates=establish(work,"stored")
        row["setup"]=delta(before)
        row["initial"]=rows(trace)
        history=s.archive.read(work/"r/state.json")["history"]
        start=clock()
        (work/"contacts/layout.json").write_text('"expanded"\n')
        if method=="fresh":
            trace,_=establish(root/"new","expanded")
            row.update(rechecks=[],proposals=4)
        else:
            trace=run(work,"research","--retest","r",*(["--all"] if method=="complete" else []))
            row.update(rechecks=trace["rechecked"],proposals=2,intermediate=rows(trace))
            need(trace["rechecked"]==([3] if method=="selective" else [1,2,3]),"Wrong replay")
            need([r["state"] for r in row["intermediate"]]==["current","current","unresolved","blocked"],
                 "Dependent conclusion stayed live")
            need(trace["remaining"]==4,"Retest spent a model round")
            packet=run(work,"research","--resume","r")
            trace=submit(work,packet,consequences(work,certificates),[[1,2],[5]])
            need(trace["remaining"]==2,"Wrong repair budget")
        row.update(correction=delta(start),final=rows(trace),checks=len(row["rechecks"])+row["proposals"])
        need(len(signed(trace))==4 and s.archive.read(work/"r/state.json")["history"][:4]==history,
             "Missing current statements or changed original history")
        row["conclusions"]=digest(signed(trace))
    except Exception as exc:
        row["error"]=str(exc)
    row["total"]=delta(before)
    return row


def validate(measurements):
    schedule=[(i,k) for i in range(3) for k in METHODS[i:]+METHODS[:i]]
    need([(r["block"],r["method"]) for r in measurements]==schedule,"Missing measurements")
    need(not any("error" in r for r in measurements),"There were failed measurements")
    need(len({digest(r["initial"]) for r in measurements})==1,"Different starting claims")
    need(len({r["conclusions"] for r in measurements})==1,"Different final claims")
    for row in measurements:
        method=row["method"]
        final=[r for r in row["final"] if r["state"]=="current"]
        need(len(final)==4 and digest(sorted((x["statement"],x["assumptions"]) for x in final))
             ==row["conclusions"],"Altered conclusions")
        need([r["state"] for r in row["initial"]]==["current"]*4,"Invalid initial states")
        if method!="fresh":
            intermediate=row["intermediate"]
            need([r["state"] for r in intermediate]==["current","current","unresolved","blocked"]
                 and row["final"][:4]==intermediate and intermediate[:2]==row["initial"][:2],
                 "Different states on correction")
        need(row["rechecks"]==dict(selective=[3],complete=[1,2,3],fresh=[])[method] and
             row["proposals"]==(4 if method=="fresh" else 2) and
             row["checks"]==len(row["rechecks"])+row["proposals"],"Different cost")
        for metric in ("cpu_s","elapsed_s"):
            need(all(0<row[phase][metric]<float("inf") for phase in ("setup","correction","total"))
                 and row["total"][metric]+1e-6>=row["setup"][metric]+row["correction"][metric],
                 "Invalid timing")


def main(output):
    with output.open("x") as out:
        for b in range(3):
            for method in METHODS[b:]+METHODS[:b]:
                with TemporaryDirectory() as tmp:
                    row=trial(Path(tmp).resolve(),method,b)
                print(json.dumps(row,sort_keys=True,allow_nan=False),file=out,flush=True)
                print(b,method,row.get("error",row["total"]),flush=True)
    validate([json.loads(line) for line in output.read_text().splitlines()])


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    args=cli.parse_args()
    main(args.output)
