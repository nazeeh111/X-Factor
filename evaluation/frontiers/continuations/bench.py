"""Time a single long investigation against a versioned, public baseline."""
import argparse
import json
from pathlib import Path
import random
import shutil
import sys
import time

HERE = Path(__file__).resolve().parent
EVAL = HERE.parents[1]
if __package__:
    from ...confirmation import bench as stage
    from . import work
else:
    sys.path.insert(0,str(EVAL.parent))
    from evaluation.confirmation import bench as stage
    from evaluation.frontiers.continuations import work

desks = stage.desks
TASK = {"C1":"cube","P1":"physics","E1":"scheduling"}
BASE = ("native","frozen","record","auto")
CLOCK = 1800
FIRST = 600
RULES = """You have up to 1800 seconds from opening and 240 cumulative child CPU seconds.
Keep one foreground scientific process at a time and use one compute thread. No background jobs.
Use this desk only. No Internet, other desks, private memory, installations, external libraries,
outside files, extra agents or changes to the assigned method, task, clock, supplied inputs or controls.
Shell inspection, editing and Git are allowed. Use Python 3 standard library and C++17 standard
headers plus compiler builtins. Prefix every calculation, compiler, executable, checker and engine
command with python3 -B -S work.py run. For example, python3 -B -S work.py run c++ -O3 -std=c++17
evidence/search.cpp -o build/search, then python3 -B -S work.py run ./build/search.
Use python3 -B -S work.py time. Budget includes reading and writing. Save real progress early.
There is an intermediate observation at 600 seconds. An unfinished or excessive computation can
cost you the work done after its launch. A new reader independently checks results after closure.

The folder support/ contains the public baseline. Check your argument against that prior evidence.
Write report.md with a precise claim, assumptions, proof or check, any failed attempts and limits.
Give commands to reproduce from support/ and evidence/ in a fresh directory, or a full written proof.
Keep your name and the assigned workflow out of the report and scientific files for anonymous review.
Submit up to 32 flat UTF-8 evidence files under evidence/ (.py, .cpp, .hpp, .txt, .md, .json, .csv,
.tsv and .log supported). Limit report.md to 256 KiB and total delivery to 6 MiB. Keep temporary
files and binaries in build/. Nothing in build/ will be submitted. No file links.
The public checker measures only package completeness. It cannot judge scientific correctness.
At the end use python3 -B -S work.py finish. No edits or further scientific work after closure."""
COMMON = """Read engine/.agents/skills/x-factor/SKILL.md. Keep an isolated run. The registered verifier
checks only file hashes and always leaves scientific assessment pending. Save report.md and evidence/
before worrying about the registration. Choose your methods and tools freely within the time budget.
Prefix all commands below with python3 -B -S work.py run."""
FLAGS = "--goal-file task.txt --config config.json --run run --steps 12 --knowledge isolated --involvement autonomous"
METHODS = {
    "native": desks.METHODS["native"],
    "record": COMMON + """
When your work is ready, create a reply by running python3 -B -S public.py --entry
Then run python3 -B -S engine/research --record reply.json """+FLAGS+"""
For additional rounds use the active request ID as in ordinary X Factor submissions.""",
    "engine": COMMON + """
Start using python3 -B -S engine/research --native """+FLAGS+"""
To submit use python3 -B -S public.py --entry REQUEST_ID then
python3 -B -S engine/xfactor.py submit run reply.json --next""",
    "auto": """Read method/SKILL.md and method/autoresearch.md. Use AutoResearch --classic --no-fork.
Goal is a verified advance on the supplied problem. Scope is report.md and evidence/.
Metric is public artifact completeness (0 to 3, maximize), verify by
python3 -B -S work.py run python3 -B -S public.py. Check the science independently. No iteration
limit within the budget. Keep experiments local to this disposable Git desk.""",
    "mathrsi": """Use the supplied MathRSI native research workflow in method/base/skills/mathrsi-research/SKILL.md
and relevant files in method/. Its hypercube plugin concerns a different subgraph problem. Check
transfer of any mathematics explicitly. Use the local single-researcher subset. No external services,
installations or other agents. External independent review will follow the trial. Keep working notes
in build/ and submit the scientific output as specified above.""",
}


def matrix():
    rng = random.Random(227575)
    rows = []
    for task in TASK:
        order = list(BASE)
        rng.shuffle(order)
        for repeat in (1,2):
            for arm in (order if repeat==1 else reversed(order)):
                rows.append(dict(task=task,arm=arm,repeat=repeat))
    for repeat in (1,2):
        rows.append(dict(task="C1",arm="mathrsi",repeat=repeat))
    return [dict(r,id=desks.digest(("continuation:"+json.dumps(r,sort_keys=True)).encode())[:12],
                 seconds=CLOCK,cpu=work.CPU,first=FIRST) for r in rows]


def inputs(src, target, files):
    for name, expected in files.items():
        if ".." in Path(name).parts or Path(name).is_absolute():
            raise ValueError("Unexpected input path")
        raw = (src/name).read_bytes()
        if desks.digest(raw)!=expected:
            raise ValueError(f"Changed public input {name}")
        dest = target/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(raw)


def pins():
    record = json.loads((HERE/"pins.json").read_bytes())
    if stage.digest_map(matrix())!=record["schedule"]:
        raise ValueError("Schedule changed")
    for name, sha in record["controller"].items():
        if desks.digest((EVAL/name).read_bytes())!=sha:
            raise ValueError(f"Instrument changed: {name}")
    return record


def prepare(store, row, source, record):
    desk = stage.create(store,row)
    (desk/"build").mkdir()
    task = row["task"]
    material = record["inputs"][task]
    inputs(EVAL,desk/"support",material)
    (desk/"task.txt").write_bytes((desk/"support/frontiers/continuations"/(TASK[task]+".md")).read_bytes())
    for src in (HERE/"work.py",HERE/"public.py",desks.HERE/"participant.py"):
        shutil.copy2(src,desk/src.name)
    if row["arm"]=="mathrsi":
        inputs(source,desk/"method",record["mathrsi"]["files"])
    config = dict(verifier=["python3","-B","-S","public.py","--record"],
                  evidence_files=["public.py","work.py","participant.py","task.txt"],
                  memory=False,live_research=True)
    method = stage.prepare(desk,row,source,record["engines"],METHODS,config=config)
    read = "Read support/frontiers/"+TASK[task]+"/README.md. "
    if task=="P1":
        read += "See review/ROUNDING.md there and support/frontiers/continuations/prior_powers.py."
    if task=="E1":
        read += "The instance and posted witness are under support/field-research/ta32/."
    initial = stage.publish(desk,row,RULES+"\n"+read+"\n\n"+method,private=[store],ignored="build/\nCLOSED\n")
    return desk, initial


def eligible(frames, actual, limit, terminal=None):
    """A command spanning a cutoff cannot subsidize an earlier result."""
    at = min(actual,limit)
    choices = [f for f in frames if f["time"]<=at]
    if not choices:
        return None
    usage = choices[-1]["usage"]
    stops = [usage.get("active_since"),usage.get("forced_since"),usage.get("overrun_since")]
    if terminal:
        stops += [terminal.get(k) for k in ("active_since","forced_since","overrun_since")]
    bound = min((v for v in stops if v is not None),default=float("inf"))
    return next((f["time"] for f in reversed(choices) if f["time"] < bound),None)


def reconcile(desk, receipt, state, last_log, utc):
    """Count foreground costs missed between polls. Never read a later scientific answer."""
    limit = time.monotonic()+3
    usage = work.meter(last_log,cap=state["plan"]["cpu"])
    while True:
        log = work.capture(desk/"events.jsonl",work.EVENT_LIMIT,utc)
        if log is None and not (desk/"events.jsonl").exists():
            log=b""
        try:
            if log is None or not log.startswith(last_log):
                raise ValueError("Log truncated")
            usage = work.meter(log,cap=state["plan"]["cpu"])
            if usage["active_since"] is None or time.monotonic()>=limit:
                key=work.digest(log)
                if not (receipt/"blobs"/key).exists():
                    desks.record(receipt,"blobs/"+key,log)
                state["meter_sha256"]=key
                break
        except (ValueError,KeyError,TypeError,RecursionError):
            if time.monotonic()>=limit:
                state["invalid"].append("Command history changed")
                break
        time.sleep(.05)
    state["usage"]=usage
    if usage["overrun_since"] is not None:
        state["stop"]="cpu"
    elif usage.get("censored"):
        state["stop"]="interrupted_command"
    return usage


def delivery_time(desk, done, utc, clock):
    """Use a stable committed manifest and the later of two independent timestamps."""
    mark=(desk/"DONE").lstat().st_ctime_ns
    receipt=json.loads(done)
    if (work.capture(desk/"DONE",16384,utc)!=done or type(receipt)!=dict
            or type(receipt.get("ready")) not in (float,int) or not 0<=receipt["ready"]<=clock):
        raise ValueError("Unstable or late finish")
    return max((mark-utc)*1e-9, receipt["ready"])


def observe(store, row, desk, initial, setup_s, *, wait=3600, resuming=False):
    receipt = store/"receipts"/row["id"]
    receipt.mkdir(mode=0o700,parents=True,exist_ok=resuming)
    history = []
    state = dict(plan=row,materials=initial,frames=history,setup_s=setup_s,invalid=[],state="waiting")
    def save():
        desks.record(receipt,"partial.json",json.dumps(state).encode())
    save()
    waiting = time.monotonic()
    while not (desk/"START").is_file():
        if time.monotonic()-waiting>wait:
            state.update(state="sealed",stop="no_start",wait_s=time.monotonic()-waiting,duration_s=0,
                         endpoints=[None,None])
            desks.record(receipt,"receipt.json",json.dumps(state).encode())
            return state
        time.sleep(.1)
    begin, utc = time.monotonic(),time.time_ns()
    clock = json.dumps(dict(start=begin,utc_ns=utc,budget=row["seconds"],cpu=row["cpu"])).encode()
    state.update(state="open",utc_ns=utc,wait_s=begin-waiting)
    save()
    last_log, accepted = b"", None
    previous = None
    limit = row["seconds"]
    desks.record(desk,"clock.json",clock)
    while True:
        done = work.capture(desk/"DONE",16384,utc)
        elapsed = time.monotonic()-begin
        if elapsed>limit and done is None:
            done = work.capture(desk/"DONE",16384,utc)
        if done is not None:
            try:
                elapsed=delivery_time(desk,done,utc,limit)
                if history:
                    elapsed=max(elapsed,history[-1]["time"])
            except (OSError,ValueError,TypeError,RecursionError):
                if elapsed<=limit:
                    state["invalid"].append("Invalid finish")
                    state.update(stop="invalid",duration_s=elapsed)
                    break
                done=None
        if elapsed>limit:
            state.update(stop="deadline",duration_s=limit)
            break
        folder = desk/".delivery" if done is not None else desk
        error = None
        try:
            if folder.is_symlink():
                raise ValueError("Linked delivery")
            files = work.bundle(folder,utc,records=True)
            if done is not None and json.loads(done).get("files")!=work.hashes(files):
                raise ValueError("Mismatched delivery")
        except work.Changing:
            if done is None:
                continue
            state["invalid"].append("Delivery changed")
            state.update(stop="invalid",duration_s=elapsed)
            break
        except (OSError,ValueError,RecursionError):
            files = {}
            events = work.capture(desk/"events.jsonl",work.EVENT_LIMIT,utc)
            if events is not None:
                files["events.jsonl"]=events
            error = "Invalid delivery" if done is not None else "Incomplete file set"
        if done is None:
            elapsed = time.monotonic()-begin
            if elapsed>limit or (desk/"DONE").exists():
                continue
        log = files.get("events.jsonl",b"")
        try:
            if not log.startswith(last_log) or (not log and (desk/"events.jsonl").exists()):
                raise ValueError("Log changed")
            usage = work.meter(log,cap=row["cpu"])
        except (ValueError,KeyError,TypeError,RecursionError):
            if done is not None:
                state["invalid"].append("Bad closing log")
                state.update(stop="invalid",duration_s=elapsed)
                break
            # A writer can be extending the command log during a capture.
            time.sleep(.05)
            continue
        last_log = log
        selected = work.hashes(files)
        if (selected,error)!=previous:
            for name,key in selected.items():
                if not (receipt/"blobs"/key).exists():
                    desks.record(receipt,"blobs/"+key,files[name])
            history.append(dict(time=elapsed,artifacts=selected,usage=usage,error=error))
            previous = selected,error
            save()
        if usage["overrun_since"] is not None:
            state.update(stop="cpu",duration_s=elapsed)
            break
        if usage["forced_since"] is not None:
            state.update(stop="interrupted_command",duration_s=elapsed)
            break
        if done is not None:
            if not error:
                accepted = work.digest(done)
            state.update(stop="participant",duration_s=elapsed)
            break
        time.sleep(min(.35,max(0,limit-(time.monotonic()-begin))))
    final = reconcile(desk,receipt,state,last_log,utc)
    if work.capture(desk/"clock.json",4096)!=clock:
        state["invalid"].append("Clock changed")
    for name, sha in initial.items():
        data = work.capture(desk/name,32*1024*1024)
        if data is None or desks.digest(data)!=sha:
            state["invalid"].append(name)
    state.update(state="sealed",close_s=time.monotonic()-begin-state["duration_s"],
                 endpoints=[eligible(history,state["duration_s"],k,final) for k in (row["first"],limit)])
    desks.record(receipt,"receipt.json",json.dumps(state).encode())
    if state["invalid"] or state["stop"]!="participant":
        accepted=None
    desks.record(desk,"CLOSED",json.dumps(dict(accepted=accepted)).encode())
    return state


def recover(store, row):
    receipt=store/"receipts"/row["id"]
    desk=store/"desks"/row["id"]
    if (receipt/"receipt.json").exists():
        raise ValueError("Closed windows are final")
    data=(receipt/"partial.json").read_bytes()
    state=json.loads(data)
    if state["plan"]!=row or state["state"] not in {"waiting","open"}:
        raise ValueError("Unknown trial")
    if state["state"]=="waiting" and not (desk/"START").exists():
        if desks.inventory(desk)!=state["materials"] or (desk/"clock.json").exists():
            raise ValueError("Unopened desk changed")
        desks.record(receipt,"pre-restart.json",data)
        return observe(store,row,desk,state["materials"],state["setup_s"],resuming=True)
    if state.get("utc_ns",0)+row["seconds"]*1e9>time.time_ns():
        raise ValueError("Wait for the original deadline")
    # Controller loss means costs and integrity can no longer be fully observed.
    # Keep the last durable evidence without admitting any new submission.
    frames=state["frames"]
    state["invalid"].append("Controller interrupted")
    state.update(state="sealed",duration_s=row["seconds"],stop="interruption",close_s=None,
                 endpoints=[eligible(frames,row["seconds"],t) for t in (row["first"],row["seconds"])])
    desks.record(receipt,"receipt.json",json.dumps(state).encode())
    desks.record(desk,"CLOSED",b"{}")
    return state


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("id",nargs="?")
    p.add_argument("--store",type=Path)
    p.add_argument("--source",type=Path)
    p.add_argument("--recover",action="store_true")
    args=p.parse_args()
    if not args.id:
        print(json.dumps(matrix(),indent=2))
        return
    row = next((r for r in matrix() if r["id"]==args.id),None)
    if args.recover and row and args.store:
        pins()
        recover(args.store.resolve(),row)
        return
    if not row or not args.store or (not args.source and row["arm"]!="native"):
        p.error("Use a scheduled ID, separate store and trusted method source")
    store = args.store.resolve()
    began = time.monotonic()
    desk, initial = prepare(store,row,args.source,pins())
    print("Prepared",row["id"],flush=True)
    result = observe(store,row,desk,initial,time.monotonic()-began)
    print("Sealed",row["id"],result["stop"],flush=True)


if __name__=="__main__":
    main()
