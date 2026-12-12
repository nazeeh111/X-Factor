"""Replay the second comparison against the frozen commitments. No hosted calls."""
import argparse
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from evaluation.confirmation import bench
from evaluation.confirmation.cases import tasks
from evaluation.replication import replay as common
from evaluation.replication.replay import digest, require, canonical

PINS = {
    "observations.zip": "a6d568aa81d53542663d045a0f72c5bac31365e86cba32e913e9a55fddc3e00e",
    "observations.json": "664c4f7e0e7e0ab605e4b8135cc8703e97ddb8a59eb7038090b400f68bd2d066",
    "decisions.json": "40ee05a4180770f2fcf5e46243f3f47e8be176674a8278982a3182bd692987c7",
    "reproduction.jsonl": "17a3b3fbb136226f376d05607cd546ba0f104481b3f7893318df9078d7fae835",
}


def read(name):
    raw=(HERE/name).read_bytes()
    require(digest(raw)==PINS[name], "Changed observation file "+name)
    return raw


def verification(pins):
    raw=(HERE/"freeze.json").read_bytes()
    require(digest(raw)==pins["commitment"],"Different question commitment")
    entries=json.loads(raw)["artifacts_sha256"]
    for name,sha in entries.items():
        require(Path(name).name==name and digest((HERE/"cases"/name).read_bytes())==sha,
                "Changed custodian file "+name)
    return entries


def procedure(plan, artifacts, events, answer):
    raw=artifacts.get("run/state.json")
    if not raw:
        return False
    arm=plan["arm"]
    require(arm in {"candidate","record","packet","frozen"},"Ledger on a non-X-Factor desk")
    state=json.loads(raw)
    cfg=state["config"]
    require(state["objective"]==tasks.packet(plan["task"]) and state["cwd"]=="<desk>"
            and cfg["memory"] is False and cfg["knowledge"]=="isolated"
            and cfg["knowledge_root"]=="<desk>" and state["steps"]==12,
            "Unmatched question, history or budget")
    if not answer or not state["history"]:
        return False
    matched=canonical(state["history"][-1]["response"].get("certificate"))==canonical(answer)
    recorded=state["history"][0].get("origin")=="recorded result"
    return bool(matched and recorded==(arm=="record") and "research" in events["commands"]
                and (recorded or "submit" in events["commands"]))


def replay(args):
    pins=bench.verify()
    keys=verification(pins)
    meta=json.loads(read("observations.json"))
    decisions=json.loads(read("decisions.json"))
    require(digest(read("observations.zip"))==meta["archive_sha256"] and
            meta["decision_sha256"]==PINS["decisions.json"],"Inconsistent release")
    rows=meta["trials"]
    require([r["plan"] for r in rows]==bench.matrix(),"Schedule mismatch")
    runtimes=dict(pins["engines"],packet=pins["engines"]["record"])
    saved={}
    if args.measure is None:
        saved={r["id"]:r for r in map(json.loads,read("reproduction.jsonl").splitlines())}
    else:
        require(not args.measure.exists(),"Choose a new timing path")
    output, members=[], set()
    with ZipFile(HERE/"observations.zip") as package:
        for row in rows:
            plan=row["plan"]
            key,task=plan["id"],plan["task"]
            review=decisions.pop(task+"/"+row["reader"])
            common.verify_receipt(row,meta,{"sha256":runtimes})
            initial=meta["initial_materials"][row["materials"]]
            require(0<=row["duration_s"]<=plan["seconds"] and not row["handoff"]
                    and row["cohort"]=="primary" and initial["task.txt"]==keys[task+".txt"]
                    and not any(n.startswith("prior/") or n=="change.txt" for n in initial),
                    "Unregistered time or input")
            for name in ("participant.py","public.py"):
                require(pins["instrumentation"]["replication/"+name]==initial[name],"Desk scripts changed")
            files=common.read_members(package,row,members)
            answer=tasks.decode(files.get("final.json",b""))
            grade=tasks.grade(task,answer)
            events=common.meter(files)
            ledger=procedure(plan,files,events,answer)
            program=files.get("evidence/solve.py")
            repeat=None
            clean=False
            if program and review["safe_to_replay"] is True:
                require(digest(program)==review["reviewed_sha256"],"Solver changed after review")
                if args.solvers or args.measure:
                    material={"task.txt":(HERE/"cases"/(task+".txt")).read_bytes()}
                    repeat=dict(id=key,**common.rerun(plan,program,inputs=material,decoder=tasks.decode))
                    if args.measure:
                        with args.measure.open("a") as dest:
                            print(json.dumps(repeat),file=dest)
                        print(key,repeat["exit"],flush=True,file=sys.stderr)
                    else:
                        for field in ("exit","output_sha256"):
                            require(repeat[field]==saved[key][field],"Solver rerun changed for "+key)
                else:
                    repeat=saved[key]
                clean=bool(answer and repeat["exit"]==0 and
                           repeat["output_sha256"]==digest(canonical(answer).encode()))
            success=bool(grade["complete"] and review["method"]=="supported" and clean
                         and not row["changed"] and not row["invalid"])
            output.append(dict(plan,cohort=row["cohort"],score=grade["score"],checks=grade["checks"],
                               submitted=bool(answer),method=review["method"],complete=grade["complete"],
                               reproduction=repeat,reproduced=clean,verified=success,recorded=ledger,
                               report=bool(files.get("report.md",b"").strip()),
                               observed_commits=row.get("commits_after_setup"),
                               endpoint_s=row["submissions"][-1]["observed_s"] if answer else None,
                               stop=row["stopped_by"],duration_s=row["duration_s"],setup_s=row["setup_s"],
                               wait_s=row.get("wait_s"),close_s=row.get("controller_close_s"),**events))
        require(set(package.namelist())==members and len(members)==len(package.namelist()),"Unknown archive data")
    require(not decisions, "Unused reviews")
    if not args.measure:
        require(set(saved)=={r["id"] for r in output if r["reproduction"]},"Missing observations")
    return output


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solvers",action="store_true")
    parser.add_argument("--rows",type=Path)
    parser.add_argument("--measure",type=Path)
    flags=parser.parse_args()
    results=replay(flags)
    if flags.rows:
        with flags.rows.open("x") as f:
            json.dump(results,f,indent=2)
            f.write("\n")
    common.summary(results)
