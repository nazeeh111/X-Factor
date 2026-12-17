"""Stage a single native trial. Only this controller reads the committed input manifest."""
import argparse
import hashlib
import json
from pathlib import Path
import os
import random
import shutil
import subprocess
import time
import uuid

if __package__:
    from . import participant
else:
    import participant

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / "discovery-and-transfer"
BUDGET = {1: 240, 2: 180}
ARMS = ("native", "frozen", "candidate", "auto")
TASKS = ("R01","R02","R03")
RUNTIME = ("research", "xfactor.py", "research_policy.py", "integrations", "docs",
           "CLI.md", "catalog", ".agents/skills/x-factor")
SUPPORT = participant.ARTIFACTS
METHODS = {
    "native": "Use your normal research methods. Choose your approach, checks and use of time.",
    "auto": """Read method/SKILL.md and method/autoresearch.md. Use AutoResearch --classic --no-fork.
Goal is the scientific result requested in the input and reproducible, independently checked evidence.
Scope is evidence/solve.py, final.json and report.md. Maximize public artifact checks (0 to 3).
Verify with python3 -B -S public.py. The metric cannot judge science. Check your reasoning yourself.
Iterations unlimited within the clock. Keep experiments local to this disposable Git desk.""",
    "loop": """Read method/SKILL.md. Use the data-analysis loop with loop.run.yaml. Test each important claim
independently against the data. Submit through the same output contract.""",
    "engine": """Read engine/.agents/skills/x-factor/SKILL.md. Keep an isolated X Factor run.
Start using python3 engine/research --native --goal-file task.txt --config config.json --run run --steps 12 --involvement autonomous --knowledge isolated
On handoff if run/state.json exists, use python3 engine/research --resume run --context-file change.txt
For a fresh start with a correction, add --context-file change.txt to start.
Submit the final answer as the certificate with request_id, strategy, claim and any required intake to
python3 engine/xfactor.py submit run - --next
The supplied record checker only compares files. Scientific verification is separate. If time runs low
prioritize the actual research, final.json, report.md and evidence/solve.py.""",
}
RULES = """Use only this desk and its supplied problem. No network, other desks, saved memory, keys, other
agents or installations. Use Python 3 standard library, shell editing and file inspection. Keep one scientific
process at a time. Prefix every execution of your solver, checker or engine with python3 participant.py run
so CPU and errors are recorded. Use python3 participant.py time to see your remaining time.
Write final.json with the exact requested object. Also write a self-contained evidence/solve.py that
computes this JSON on stdout in a fresh directory containing only task.txt, any change.txt and the solver.
Include the actual calculation and useful checks. No reading final.json or precomputed caches in the solver.
In report.md explain the method, assumptions, limitations and any corrections. Avoid names of agents and
methods in the report so a reviewer can read it blind. Preserve an answer before the deadline.
python3 participant.py run python3 -B -S public.py measures only artifact completeness and consistency.
Finish with python3 participant.py finish. Do not alter task files, clock, instrumentation or assigned method.
If prior/ exists it is the previous researcher's handoff, not proof. Submit a complete revised object."""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inventory(root):
    return {p.relative_to(root).as_posix():digest(p.read_bytes()) for p in sorted(root.rglob("*"))
            if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts}


def matrix(*, exploratory=False):
    rows = []
    rng = random.Random(321)
    for task in TASKS:
        order = list(ARMS)
        rng.shuffle(order)
        for repeat in (1,2):
            for arm in (order if repeat==1 else reversed(order)):
                token = digest(f"v1:{task}:{repeat}:{arm}".encode())[:10]
                rows.extend(dict(id=token+str(s), task=task, arm=arm, stage=s, repeat=repeat,
                                 seconds=BUDGET[s], previous=token+"1" if s==2 else None) for s in (1,2))
            rows.append(dict(id=digest(f"v1:{task}:{repeat}:fresh".encode())[:10]+"2",
                             task=task, arm="fresh", stage=2, repeat=repeat, seconds=BUDGET[2], previous=None))
    if exploratory:
        for task in TASKS:
            for repeat in (1, 2):
                token = digest(f"v1:{task}:{repeat}:loop".encode())[:10]
                rows.extend(dict(id=token+str(s), task=task, arm="loop", stage=s, repeat=repeat,
                                 seconds=BUDGET[s], previous=token+"1" if s==2 else None) for s in (1,2))
    return rows


def stage_runtime(src, dest):
    if not src or not src.is_dir():
        raise ValueError("Supply a trusted runtime directory")
    for name in RUNTIME:
        source = src / name
        target = dest / name
        if source.is_dir():
            shutil.copytree(source, target, ignore=shutil.ignore_patterns("*.pyc","__pycache__",".DS_Store"))
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source,target)
    return digest(json.dumps(inventory(dest),sort_keys=True).encode())


def handoff(store, desk, row, *, published=None):
    if not row["previous"]:
        return {}
    archive=store/"receipts"/row["previous"]
    last=json.loads((archive/"receipt.json").read_bytes())
    expected = dict(row, id=row["previous"], stage=1, previous=None, seconds=BUDGET[1])
    if last.get("state") != "sealed" or last.get("plan") != expected:
        raise ValueError("Wrong or unsealed handoff")
    if last.get("changed") or last.get("invalid"):
        return {"quarantined": "Stage one failed an integrity check."}
    copied={}
    for name, sha in last["artifacts"].items():
        if name not in SUPPORT or name=="events.jsonl":
            continue
        data=(archive/name).read_bytes()
        if digest(data)!=sha:
            raise ValueError("Sealed evidence changed")
        dest=desk/"prior"/name
        if name=="run/state.json":
            if row["arm"] not in ("candidate","frozen"):
                continue
            # Only the two absolute paths owned by this fixture may move.
            try:
                state = json.loads(data)
                if not isinstance(state, dict) or not isinstance(state.get("history"), list):
                    raise ValueError("Incomplete checkpoint")
            except (UnicodeError, ValueError, RecursionError):
                copied["checkpoint_error"] = "Invalid checkpoint"
                continue
            previous=str(store/"desks"/row["previous"])
            cfg=json.loads((desk/"config.json").read_bytes())
            expected=dict(cfg, knowledge="isolated", memory=False, knowledge_root=previous)
            if (state.get("cwd") != previous or state.get("config") != expected or state.get("configuration_history")
                    or state.get("objective") != (desk/"task.txt").read_text() or state.get("steps") != 12):
                copied["checkpoint_error"] = "Unexpected checkpoint configuration"
                continue
            state["cwd"]=state["config"]["knowledge_root"]=str(published or desk)
            dest=desk/name
            data=json.dumps(state,indent=2).encode()
            if str(store).encode() in data.replace(str(published or desk).encode(), b""):
                copied["checkpoint_error"] = "Unexpected path in saved checkpoint"
                continue
        if str((store / "desks" / row["previous"])).encode() in data:
            copied["omitted_path"] = name
            continue
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
        copied[name]=[sha,digest(data)]
    return copied


def stage(store, row, inputs, source=None):
    published = store/"desks"/row["id"]
    if published.exists() or (store/"receipts"/row["id"]).exists():
        raise ValueError("A scheduled trial cannot be overwritten")
    if row["previous"] and not (store/"receipts"/row["previous"]/"receipt.json").is_file():
        raise ValueError("Predecessor not sealed")
    desk = store/"preparation"/uuid.uuid4().hex
    desk.mkdir(mode=0o700,parents=True)
    (desk/"evidence").mkdir()
    files=json.loads((HERE/"freeze.json").read_bytes())["artifacts_sha256"]
    for i in range(1,row["stage"]+1):
        name=f"{row['task']}.{i}.txt"
        content=(inputs/name).read_bytes()
        if digest(content)!=files[name]:
            raise ValueError("Wrong version of participant input")
        (desk/("task.txt" if i==1 else "change.txt")).write_bytes(content)
    for name in ("participant.py","public.py"):
        shutil.copy2(HERE/name,desk/name)
    method=row["arm"]
    if method in ("candidate","frozen","fresh"):
        method="engine"
        actual = stage_runtime(source,desk/"engine")
        pins = json.loads((HERE/"runtime-pins.json").read_bytes())
        key = "candidate" if row["arm"] == "fresh" else row["arm"]
        if actual != pins["sha256"][key]:
            raise ValueError("Runtime files differ from the registered version")
        (desk/"config.json").write_text(json.dumps(dict(verifier=["python3","-B","-S","public.py","--record"],
            evidence_files=["public.py","task.txt"],memory=False,live_research=True)))
    elif method in ("auto","loop"):
        if method=="auto":
            for item in json.loads((ARCHIVE/"baseline.json").read_bytes())["files"]:
                name=item["path"].removeprefix(".agents/skills/autoresearch/")
                data=(source/name).read_bytes()
                if digest(data)!=item["sha256"]:
                    raise ValueError("Upstream method does not match pin")
                dest=desk/"method"/name
                dest.parent.mkdir(exist_ok=True,parents=True)
                dest.write_bytes(data)
        else:
            (desk/"method").mkdir()
            for name in ("SKILL.md","LICENSE"):
                data = (source/name).read_bytes()
                if digest(data) != json.loads((HERE/"runtime-pins.json").read_bytes())["loop"][name]:
                    raise ValueError("Analysis method differs from pinned version")
                (desk/"method"/name).write_bytes(data)
            (desk/"loop.run.yaml").write_text("dataset: task.txt\nquestion: Solve all supplied objectives and corrections\nreport: report.md\nanalysis_cmd: python3\nsandbox_root: evidence\nbudget: 8\npatience: 2\n")
    (desk/"METHOD.md").write_text(RULES+"\n\n"+METHODS[method]+"\n")
    (desk/".gitignore").write_text("*.pyc\n__pycache__/\nclock.json\nevents.jsonl\nDONE\nworker.lock\nSTART\n.delivery/\nautoresearch/\n")
    copied=handoff(store,desk,row,published=published)
    initial=inventory(desk)
    if any(p.is_symlink() for p in desk.rglob("*")):
        raise ValueError("A trial may not inherit links")
    if any(Path(path).name.lower() in {"tasks.py","truth.json","reference.py","independent.py","freeze.json",
                                     "rubric.md","rubric.json","solution.json","answers.json"}
           or path.startswith(("evaluation/","engine/evaluation/")) for path in initial):
        raise ValueError("Unexpected evaluator material")
    for name in initial:
        data = (desk / name).read_bytes().replace(str(published).encode(), b"")
        if any(path in data for path in [str(store).encode(), str(inputs.resolve()).encode()]):
            raise ValueError(f"Unexpected trial path in {name}")
    subprocess.run(["git","init","-q","-b","codex/trial"],cwd=desk,check=True)
    if method=="auto":
        for cmd in (["add","."],
                    ["-c","user.name=Trial","-c","user.email=local@invalid","commit","-q","-m","Public inputs"]):
            subprocess.run(["git",*cmd],cwd=desk,check=True)
    published.parent.mkdir(parents=True, exist_ok=True)
    try:
        desk.rename(published)
    except PermissionError:
        # Some managed projects allow file creation but disallow directory renames.
        # The participant receives the path only after the complete copy is checked.
        shutil.copytree(desk, published)
        if inventory(published) != initial:
            raise ValueError("The prepared inputs changed during staging")
    return published, initial, copied


def record(folder, name, data):
    path=folder/name
    path.parent.mkdir(exist_ok=True,parents=True)
    tmp=path.with_suffix(path.suffix+".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


def monitor(store, row, desk, initial, copied, wait=3600, setup_s=None, *, resume_wait=False):
    dest = store / "receipts" / row["id"]
    if resume_wait:
        if (dest/"receipt.json").exists() or (desk/"START").exists() or (desk/"clock.json").exists():
            raise ValueError("An opened trial cannot restart")
        previous = json.loads((dest/"partial.json").read_bytes())
        if (previous.get("state") != "waiting" or previous["plan"] != row or previous["handoff"] != copied
                or previous["materials"] != initial or inventory(desk) != initial):
            raise ValueError("The original unopened desk no longer matches")
        record(dest, "before-interruption.json", json.dumps(previous, indent=2).encode())
    else:
        dest.mkdir(mode=0o700, parents=True)
    waiting = time.monotonic()
    summary = dict(plan=row, materials=initial, handoff=copied, artifacts={}, submissions=[], state="waiting",
                   setup_s=setup_s, model_tokens=None, human_interventions=None, changed=[], invalid=[])
    record(dest, "partial.json", json.dumps(summary).encode())
    while not (desk/"START").is_file():
        if time.monotonic()-waiting > wait:
            summary.update(state="sealed", stopped_by="no_start", duration_s=0, wait_s=time.monotonic()-waiting)
            summary["invalid"].append("No participant start")
            record(dest, "receipt.json", json.dumps(summary, indent=2).encode())
            return summary
        time.sleep(.1)
    began, utc = time.monotonic(), time.time_ns()
    clock = json.dumps(dict(start=began, budget=row["seconds"], utc_ns=utc)).encode()
    summary.update(utc_ns=utc, state="open", wait_s=began-waiting)
    record(dest, "partial.json", json.dumps(summary).encode())
    record(desk, "clock.json", clock)

    def observe(name, data, elapsed):
        old = summary["artifacts"].get(name)
        sha = digest(data) if data is not None else None
        if sha == old:
            return
        if sha is None:
            del summary["artifacts"][name]
        else:
            summary["artifacts"][name] = sha
            record(dest, name, data)
        if name == "final.json":
            if sha is not None:
                record(dest, "attempts/"+sha+".json", data)
            summary["submissions"].append(dict(observed_s=round(elapsed, 6), sha256=sha))
        record(dest, "partial.json", json.dumps(summary).encode())

    while True:
        done = participant.capture(desk/"DONE", 4096, utc)
        elapsed = time.monotonic()-began
        if elapsed > row["seconds"]:
            summary.update(duration_s=row["seconds"], stopped_by="deadline")
            break
        if done is not None:
            # Read the selection fixed by the participant's finish call. Shutdown
            # checks contribute to controller overhead, never the participant time.
            summary.update(duration_s=elapsed, stopped_by="participant")
            delivery = desk/".delivery"
            try:
                hashes = json.loads(done)
                if not isinstance(hashes, dict) or set(hashes) - set(SUPPORT) or delivery.is_symlink():
                    raise ValueError("Bad finish manifest")
                for name in SUPPORT:
                    data = participant.capture(delivery / name, participant.limit(name), utc) if name in hashes else None
                    if name in hashes and (data is None or digest(data) != hashes[name]):
                        raise ValueError("Mismatched artifact")
                    observe(name, data, elapsed)
            except (ValueError, UnicodeError, RecursionError):
                summary["invalid"].append("Invalid delivery")
                observe("final.json", None, elapsed)
            break
        for name in SUPPORT:
            data = participant.capture(desk/name, participant.limit(name), utc)
            elapsed = time.monotonic()-began
            if elapsed > row["seconds"] or (desk/"DONE").exists():
                break
            observe(name, data, elapsed)
        left = row["seconds"]-(time.monotonic()-began)
        if left > 0 and not (desk/"DONE").exists():
            time.sleep(min(.1, left))
    if participant.capture(desk/"clock.json", 4096) != clock:
        summary["changed"].append("clock.json")
    for name, sha in initial.items():
        if name == "run/state.json":
            continue
        data = participant.capture(desk/name, 32*1024*1024)
        if data is None or digest(data) != sha:
            summary["changed"].append(name)
    summary.update(state="sealed", controller_close_s=time.monotonic()-began-summary["duration_s"])
    record(dest, "receipt.json", json.dumps(summary, indent=2).encode())
    print("Sealed",row["id"],summary["stopped_by"],len(summary["submissions"]),flush=True)
    return summary


def recover(store, row):
    """Keep only observations persisted before interruption. Never reopen a question."""
    desk = store / "desks" / row["id"]
    folder = store / "receipts" / row["id"]
    if (folder / "receipt.json").exists():
        raise ValueError("The observation has already closed")
    prior = json.loads((folder / "partial.json").read_bytes())
    if prior["plan"] != row:
        raise ValueError("Different schedule")
    if prior["state"] == "waiting" and not (desk / "START").exists():
        return monitor(store, row, desk, prior["materials"], prior["handoff"],
                       setup_s=prior["setup_s"], resume_wait=True)
    if prior["state"] not in {"open", "waiting"}:
        raise ValueError("Unknown receipt state")
    if prior.get("utc_ns", 0) + row["seconds"] * 1e9 > time.time_ns():
        raise ValueError("The original deadline has not passed")
    prior.update(state="sealed", stopped_by="interruption", duration_s=row["seconds"],
                 controller_close_s=None)
    prior["invalid"].append("Controller interrupted. No new files admitted.")
    record(folder, "receipt.json", json.dumps(prior, indent=2).encode())
    return prior


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("id",nargs="?")
    p.add_argument("--store",type=Path)
    p.add_argument("--inputs",type=Path)
    p.add_argument("--source",type=Path)
    p.add_argument("--recover", action="store_true", help="Recover a stopped controller from its last durable observation")
    args=p.parse_args()
    plans=matrix(exploratory=True)
    if not args.id:
        print(json.dumps(plans,indent=2))
        return
    # A technical replication has its own identifier and cannot replace a scheduled observation.
    row=next((x for x in plans if x["id"]==args.id.removeprefix("retry-")),None)
    if row is not None and args.id.startswith("retry-"):
        if args.store is None:
            p.error("Supply the original store")
        first = row["previous"] or row["id"]
        previous = json.loads((args.store/"receipts"/first/"receipt.json").read_bytes())
        if previous["stopped_by"] != "no_start" or previous["artifacts"]:
            p.error("A technical replication is limited to a documented failure before opening")
        row = dict(row, id=args.id, previous="retry-"+first if row["previous"] else None)
    if args.recover and row and args.store:
        recover(args.store.resolve(), row)
        return
    if row is None or args.store is None or args.inputs is None:
        p.error("Supply a scheduled ID, an empty/private trial store and the frozen inputs")
    store=args.store.resolve()
    started=time.monotonic()
    try:
        data=stage(store,row,args.inputs,args.source)
    except Exception as error:
        key = f"{row['id']}-{time.time_ns()}.json"
        failure = dict(plan=row, setup_s=time.monotonic()-started, failure=type(error).__name__)
        record(store/"aborted", key, json.dumps(failure).encode())
        raise
    setup_s=time.monotonic()-started
    print("Prepared",data[0],flush=True)
    monitor(store,row,*data,setup_s=setup_s)


if __name__=="__main__":
    main()
