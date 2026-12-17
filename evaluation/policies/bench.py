"""Compare repeated native proposals under one feedback contract."""
import argparse
import json
from pathlib import Path
import random
import resource
import shutil
import subprocess
import sys
import time

import fun
from ledger import Ledger
import training

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from evaluation.confirmation import bench as stage
desks=stage.desks

ARMS=("native","frozen","revised","auto","funsearch")
CAP=8
SECONDS=900
COMMON="""Use this desk alone. Read task.txt and your assigned instructions. No external information, memory,
agents, code evaluation or additional solvers. The scientific proposal budget is eight, with 900 seconds
including reading, scoring and thinking. Each call python3 -B -S ask.py 'EXPRESSION' spends one proposal
and returns a training score and the individual panel scores. Invalid proposals cost a turn too.
Use python3 -B -S ask.py time or python3 -B -S ask.py finish. One command at a time.
Read-only inspection of your supplied materials, writing personal notes and Git are allowed.
Only ask.py may submit, and no additional computation is permitted. Do not alter the instrument.
After you spend eight proposals, reach the exact training optimum or finish early, stop. The server
retains the best public result, earliest on ties. You do not need to submit a separate final answer."""
METHODS={
    "native":"Choose your own approach to the design problem.",
    "auto":"""Read method/SKILL.md and method/autoresearch.md. Use AutoResearch --classic --no-fork.
Optimize the training ppm in policy.txt. The console writes it, scores it and retains the best rule.
Use ask.py with each new expression as the verification command. Keep all commits in this disposable Git desk.""",
    "engine":"""Read engine/.agents/skills/x-factor/SKILL.md and use X Factor in this desk.
The host starts a native isolated run, forwards the actual packets and handles JSON submission,
intake, verification, IDs and progress for you. You choose each scientific certificate.
Respond to each packet by proposing the next expression through ask.py.""",
    "funsearch":"""Complete each supplied FunSearch priority function. Use ask.py with the expression only.
The host handles the return statement, evaluates it on the panels and returns your next sampler prompt.""",
}


def matrix():
    # Rotate and reverse order by task and repeat, without consulting outcomes.
    order=list(ARMS)
    random.Random(3407).shuffle(order)
    rows=[]
    for repeat in range(1,4):
        for i,task in enumerate(training.TASKS):
            j=(2*(repeat-1)+i)%len(order)
            block=order[j:]+order[:j]
            if repeat%2==i:
                block.reverse()
            for arm in block:
                k=f"robust-v1:{task}:{repeat}:{arm}"
                rows.append(dict(task=task,arm=arm,repeat=repeat,id=desks.digest(k.encode())[:12],
                                 seed=1730+100*i+repeat,seconds=SECONDS,limit=CAP))
    return rows


def verify():
    pins=json.loads((HERE/"pins.json").read_bytes())
    if pins["schedule"]!=stage.digest_map(matrix()):
        raise ValueError("Policy schedule changed")
    for name,sha in pins["instrumentation"].items():
        if desks.digest((HERE.parent/name).read_bytes())!=sha:
            raise ValueError("Different instrument "+name)
    return pins


def prepare(store,row,source,pins):
    desk=stage.create(store,row)
    for p in (".asks",".public"):
        (desk/p).mkdir()
    shutil.copy2(HERE/"ask.py",desk/"ask.py")
    task=row["task"]
    prompt=f"Task {task}. L = {training.TASKS[task]}.\n\n"+(HERE/"question.txt").read_text()
    (desk/"task.txt").write_text(prompt)
    # Everyone can read the same training population and assessor.
    evidence=["training.json","panels.py","priority.py","training.py"]
    for name in evidence:
        shutil.copy2(HERE/name,desk/name)
    arm="record" if row["arm"]=="revised" else row["arm"]
    cfg=dict(verifier=["python3","-B","-S","training.py",task],memory=False,live_research=True,
             evidence_files=["task.txt",*evidence],timeout=180)
    method=stage.prepare(desk,dict(row,arm=arm),source,pins["engines"],METHODS,config=cfg)
    (desk/"policy.txt").write_text("d\n")
    initial=stage.publish(desk,row,COMMON+"\n\n"+method,private=[store],
                          ignored=".asks/\n.public/\nrun/\nentry.json\nCLOSED\n")
    return desk,initial


def cpu():
    u=resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time()+u.ru_utime+u.ru_stime


def message(expr,score,results,n):
    detail="Invalid proposal" if score is None else f"{score} ppm. Panels "+str([r["ppm"] for r in results])
    return f"Round {n}/{CAP}. Expression {expr!r}. {detail}."


def run(store,row,source=None,upstream=None,*,wait=3600,pins=None,recover=False):
    setup_start=time.monotonic()
    cpu_start=cpu()
    folder=store/"receipts"/row["id"]
    version=pins or verify()
    previous={}
    if recover:
        if (folder/"receipt.json").exists():
            raise ValueError("A completed trial is final")
        previous=json.loads((folder/"partial.json").read_bytes())
        desk=store/"desks"/row["id"]
        if previous["plan"]!=row:
            raise ValueError("Different schedule")
        initial=previous["materials"]
        if previous["state"]=="open" or (desk/"START").exists():
            if previous.get("utc_ns",0)+row["seconds"]*1e9>time.time_ns():
                raise ValueError("The original deadline has not passed")
            previous.update(state="sealed",stop="interruption",elapsed_s=row["seconds"],cpu_s=None,close_s=None)
            previous["invalid"].append("Controller interrupted, integrity incomplete")
            desks.record(folder,"receipt.json",json.dumps(previous,indent=2).encode())
            return previous
        if previous["state"]!="waiting" or desks.inventory(desk)!=initial or (desk/"clock.json").exists():
            raise ValueError("Unopened workspace changed")
        desks.record(folder,"pre-restart.json",json.dumps(previous).encode())
    else:
        desk,initial=prepare(store,row,source,version)
        folder.mkdir(parents=True,exist_ok=False)
    panels=training.training(row["task"])
    if row["arm"]=="funsearch":
        fun.load_upstream(upstream)
    engine=Ledger(desk,row["task"]) if row["arm"] in {"frozen","revised"} else None
    start_time=time.monotonic()
    state=dict(plan=row,materials=initial,state="waiting",setup_s=previous.get("setup_s",0)+start_time-setup_start,
               setup_cpu=previous.get("setup_cpu",0)+cpu()-cpu_start,
               proposals=[],invalid=[],feedback=[],inference_tokens=None)
    def save():
        desks.record(folder,"partial.json",json.dumps(state).encode())
    save()
    print("Prepared",row["id"],flush=True)
    while not (desk/"START").is_file():
        if time.monotonic()-start_time>wait:
            state.update(stop="no_start",state="sealed",elapsed_s=0,wait_s=time.monotonic()-start_time,
                         cpu_s=0,close_s=0)
            desks.record(folder,"receipt.json",json.dumps(state).encode())
            return state
        time.sleep(.1)
    begin,opened,usage=time.monotonic(),time.time_ns(),cpu()
    state.update(state="open",utc_ns=opened,wait_s=begin-start_time)
    save()
    clock=json.dumps(dict(start=begin,budget=row["seconds"],utc_ns=opened)).encode()
    desks.record(desk,"clock.json",clock)
    def elapsed():
        return time.monotonic()-begin
    def left():
        return max(0,row["seconds"]-elapsed())
    def publish(i,feedback,prompt,closed):
        obj=dict(prompt=prompt,feedback=feedback,closed=closed)
        raw=json.dumps(obj).encode()
        stamp=elapsed()
        state["feedback"].append(dict(index=i,time=stamp,bytes=len(raw),sha256=desks.digest(raw),
                                      prompt_bytes=len(prompt.encode()),late=not left()))
        desks.record(folder,f"feedback/{i}.json",raw)
        if left():
            desks.record(desk,f".public/{i}.json",raw)
        save()
    def step(prompt,reply):
        source_text,value,choices=reply
        proposals=state["proposals"]
        i=len(proposals)
        if i:
            event=proposals[-1]
            if source_text!=event["expression"]:
                raise ValueError("Reply routing mismatch")
            event.update(value=value,panels=[r["ppm"] for r in choices],evaluated_s=elapsed(),cpu_s=cpu()-usage)
        else:
            state.update(baseline=value)
        save()
        if engine and left():
            prompt=engine.submit(source_text,value,left()) if i else engine.begin(left())
            state["engine_calls"]=engine.commands
            state["ledger_rounds"]=engine.rounds
        done=i>=row["limit"] or value==1000000 or not left()
        publish(i,message(source_text,value,choices,i),prompt if not done else "",done)
        if done:
            state["stop"]="deadline" if not left() else "optimum" if value==1000000 else "budget"
            return None
        request=desk/f".asks/{i+1}.json"
        while left() and not request.is_file():
            time.sleep(min(.08,left()))
        raw=desks.participant.capture(request,4096,opened)
        stamp=elapsed()
        if stamp>row["seconds"] or raw is None:
            state["stop"]="deadline" if not left() else "missing_request"
            return None
        obj=json.loads(raw)
        if obj=={"finish":True}:
            publish(i+1,"Retained the best public proposal.","",True)
            state["stop"]="participant"
            return None
        if set(obj)!={"proposal"} or not isinstance(obj["proposal"],str):
            raise ValueError("Malformed console command")
        proposals.append(dict(index=i+1,submitted_s=stamp,expression=obj["proposal"],sha256=desks.digest(raw)))
        save()
        return obj["proposal"]
    try:
        if row["arm"]=="funsearch":
            fun.run(upstream,panels,step,seed=row["seed"])
        else:
            expression="d"
            while expression is not None:
                verdict=training.verdict(panels,expression)
                value=verdict.get("progress_metric",{}).get("value")
                results=[{"ppm":x} for x in verdict.get("panel_ppm",[])]
                expression=step("",(expression,value,results))
    except (ValueError,KeyError,TypeError,RuntimeError,OSError,subprocess.SubprocessError,RecursionError) as exc:
        state["stop"]="deadline" if not left() else "instrument_error"
        state["error"]=type(exc).__name__
        desks.record(folder,"error.txt",str(exc).encode())
    state.update(elapsed_s=min(row["seconds"],elapsed()),cpu_s=cpu()-usage)
    for name,key in initial.items():
        if name=="policy.txt":
            continue
        data=desks.participant.capture(desk/name,32*1024*1024)
        if data is None or desks.digest(data)!=key:
            state["invalid"].append(name)
    if desks.participant.capture(desk/"clock.json",4096)!=clock:
        state["invalid"].append("clock.json")
    if engine:
        raw=desks.participant.capture(desk/"run/state.json",2000000,opened)
        if raw:
            desks.record(folder,"run/state.json",raw)
            state["ledger_sha256"]=desks.digest(raw)
    if row["arm"]=="auto":
        log=desk/".git/logs/HEAD"
        state["commits"]=max(0,len(log.read_text().splitlines())-1) if log.is_file() else 0
    state.update(state="sealed",close_s=elapsed()-state["elapsed_s"])
    desks.record(folder,"receipt.json",json.dumps(state,indent=2).encode())
    desks.record(desk,"CLOSED",b"1")
    print("Sealed",row["id"],state["stop"],flush=True)
    return state


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("id",nargs="?")
    p.add_argument("--store",type=Path)
    p.add_argument("--source",type=Path)
    p.add_argument("--upstream",type=Path)
    p.add_argument("--recover",action="store_true")
    a=p.parse_args()
    if not a.id:
        print(json.dumps(matrix(),indent=2))
    else:
        trial=next((r for r in matrix() if r["id"]==a.id),None)
        if not trial or not a.store or (trial["arm"]=="funsearch" and not a.upstream):
            p.error("Supply an ID, private store and appropriate source")
        run(a.store.resolve(),trial,a.source,a.upstream,recover=a.recover)
