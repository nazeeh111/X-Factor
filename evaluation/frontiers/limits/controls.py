"""Exercise the actual desk, clock and package checks. No invocation of a research model."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from subprocess import check_output, run as execute
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bench

prior,work,desks=bench.prior,bench.work,bench.desks


def require(value,why):
    if not value:
        raise ValueError(why)


def reject(func,*args):
    try:
        func(*args)
    except (ValueError,FileExistsError):
        return
    raise AssertionError("Negative control accepted")


def times():
    def event(kind,t,**values):
        return (json.dumps(dict(kind=kind,elapsed=t,**values))+"\n").encode()
    start=event("launch",870,category="solver",tool="python")
    finish=event("exit",902,cpu=20,wall=32,code=0)
    frames=[dict(time=t,usage=work.meter(data))
            for t,data in ((800,b""),(899,start),(910,start+finish))]
    require(prior.eligible(frames,915,900)==800,"Partial work at first cutoff")
    require(prior.eligible(frames,915,2700)==910,"Later work")
    for end in (b"",event("exit",902,cpu=241,code=0,wall=32),
                event("exit",902,cpu=20,wall=32,code=-9,forced=True)):
        last=work.meter(start+end)
        require(prior.eligible(frames,915,2700,last)==800,"Work past command budget")
    reject(work.meter,start+start)
    reject(work.meter,finish)


def stage_test(store,row,source,record):
    arm,task=row["arm"],row["task"]
    desk,initial=bench.prepare(store,row,source,record)
    require(desks.inventory(desk)==initial and "run/state.json" not in initial,"History leak")
    require((desk/"task.txt").read_bytes()==bench.question(task),"Wrong question")
    # Competing method, added key, private copy, absent support and a forged instruction digest.
    for key in ("answer.py","assessment.md","engine/evaluation/key.txt","run/state.json","METHOD.md"):
        reject(bench.audit,row,{**initial,key:"0"*64},record)
    changed=dict(row,arm="native" if arm!="native" else "current")
    opposite=next(r for r in record["schedule"] if all(r[k]==changed[k] for k in ("arm","task","repeat")))
    reject(bench.audit,opposite,initial,record)
    if len(bench.inputs(task))>1:
        reject(bench.audit,row,{k:v for k,v in initial.items() if not k.startswith("support/")},record)
    if arm=="short":
        peer=next(r for r in record["schedule"] if r["arm"]=="current" and r["task"]==task and r["repeat"]==row["repeat"])
        reject(bench.audit,peer,initial,record)
        reject(bench.audit,row,{**initial,bench.SKILL:"0"*64},record)
    reject(bench.prepare,store,row,source,record)

    def ask(*args):
        return check_output([sys.executable,"-B","-S","work.py",*args],cwd=desk,timeout=120,
                            env={"PATH":"/usr/bin:/bin","LANG":"C","TRIAL_TEST":"not shared"})

    def run(*args):
        return ask("run",sys.executable,"-B","-S",*args)

    with ThreadPoolExecutor(max_workers=1) as observers:
        observer=observers.submit(prior.observe,store,row,desk,initial,0,wait=40)
        try:
            out=ask("start")
            require(b"2700 seconds" in out and b"900 seconds" in out and out.count(b"* Level ")==3,
                    "Incorrect opening prompt")
            sandbox=run("-c", """from pathlib import Path
import os,tempfile
root=Path.cwd()/"build"
assert not os.getenv("TRIAL_TEST") and Path.home().resolve()==Path.cwd().parents[1]/"cache"/Path.cwd().name
assert Path(tempfile.gettempdir()).resolve()==root/"tmp"
assert not (Path.home()/"sample").exists()
(Path.home()/"sample").write_text("private")
print("local")
""")
            require(sandbox==b"local\n","Nonlocal cache")
            require(run("public.py").strip()==b"0","Missing submission")
            (desk/"report.md").write_text("No evidence. This does not check anything. "*4)
            require(run("public.py").strip()==b"3","Packaging signal changed")
            if task=="engineering" and arm=="native":
                (desk/"build/probe.cpp").write_text('#include <iostream>\nint main(){std::cout << 42;}\n')
                ask("run","c++","-std=c++17","build/probe.cpp","-o","build/probe")
                require(ask("run","./build/probe")==b"42","C++ unavailable")
            if arm in ("current","short","frozen"):
                if arm=="frozen":
                    run("engine/research","--native",*prior.FLAGS.split())
                    request=json.loads((desk/"run/state.json").read_bytes())["pending"]
                    run("public.py","--entry",request["request_id"])
                    run("engine/xfactor.py","submit","run","reply.json","--next")
                else:
                    run("public.py","--entry")
                    run("engine/research","--record","reply.json",*prior.FLAGS.split())
                state=json.loads((desk/"run/state.json").read_bytes())
                require(state["config"]["knowledge"]=="isolated" and state["config"]["memory"] is False,
                        "Non-isolated run")
                check=state["history"][0]["check"]
                require(check["status"]=="unresolved" and "Manifest matches" in check["detail"],
                        "False verification or manifest mismatch")
            if task=="engineering" and arm=="native":
                (desk/"task.txt").write_bytes(b"Changed input")
        finally:
            if not (desk/"report.md").exists():
                (desk/"report.md").write_text("Interrupted control")
            p=execute([sys.executable,"-B","-S","work.py","finish"],
                      cwd=desk,timeout=90,capture_output=True)
        receipt=observer.result(timeout=60)
    altered=task=="engineering" and arm=="native"
    require(receipt["stop"]=="participant" and receipt["invalid"]==(["task.txt"] if altered else [])
            and bool(p.returncode)==altered,"Ineligible delivery")
    require(len(set(receipt["endpoints"]))==1 and receipt["endpoints"][0] is not None,"Early closure")
    require(receipt["usage"]["failures"]==0,"Control command failed")
    print(task,arm,len(initial),"files",receipt["usage"]["launches"],"commands",flush=True)


def main():
    p=ArgumentParser(description=__doc__)
    for label in ("frozen","current","mathrsi","auto"):
        p.add_argument("--"+label,type=Path)
    options=p.parse_args()
    record=bench.pins()
    rows=record["schedule"]
    require(len({r["id"] for r in rows})==len(rows)==32,"Invalid schedule")
    for task in bench.TASKS:
        arms=[r["arm"] for r in rows if r["task"]==task]
        want=set(bench.ARMS)|({"mathrsi"} if task=="math" else set())
        require(arms==arms[::-1] and set(arms)==want and len(arms)==2*len(want),"Unmatched trials")
    times()
    with TemporaryDirectory() as folder:
        store=Path(folder).resolve()
        for row in rows[:16]:
            key="current" if row["arm"]=="short" else row["arm"]
            other=getattr(options,key,None)
            if key!="native" and other is None:
                continue
            stage_test(store,row,other,record)
        if options.current and options.frozen:
            row=next(r for r in rows if r["arm"]=="frozen")
            reject(bench.prepare,store/"swapped",row,options.current,record)
    print("Schedule, budget, desk and delivery controls passed.")


if __name__=="__main__":
    main()
