"""Reconstruct the two cohorts, grade every observation and rerun cleared solvers."""
from argparse import ArgumentParser
from collections import Counter
import json
import math
from pathlib import Path
import sys
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1])]
import bench
import rerun
from evaluation.replication import replay as common
from evaluation.replication.replay import digest,require,map_digest

INPUTS=("base","correction","stress")
RELEASE="ad451269b2553095f85f89af7607852ccd241459e5b41537a693a43b8b78fc4b"


def read(name,pins):
    raw=(HERE/name).read_bytes()
    require(digest(raw)==pins[name], "Changed evidence "+name)
    return raw


def packet(plan,pins,files):
    """Reconstruct every non-engine byte given to the participant."""
    arm=plan["arm"]
    task=plan["task"]
    row={"question.txt":files[task+"/question.txt"],"input.json":files[task+"/base.json"],
         "participant.py":pins["participant"],"public.py":pins["instrumentation"]["paper-transfer/public.py"]}
    if arm in ("native","auto"):
        message=bench.desks.METHODS[arm]
        if arm=="auto":
            items=json.loads((bench.desks.ARCHIVE/"baseline.json").read_bytes())["files"]
            for item in items:
                row["method/"+item["path"].removeprefix(".agents/skills/autoresearch/")]=item["sha256"]
    elif arm=="loop":
        message=bench.LOOP
        row.update({"method/"+k:h for k,h in pins["loop"].items()})
        row["loop.run.yaml"]=digest(b"dataset: input.json\nquestion: Reproduce the requested quantities from question.txt\nreport: report.md\nanalysis_cmd: python3\nsandbox_root: evidence\nbudget: 8\npatience: 2\n")
    else:
        cfg=dict(verifier=["python3","-B","-S","public.py","--record"],memory=False,live_research=True,
                 evidence_files=["public.py","question.txt","input.json","evidence/solve.py","final.json"])
        row["config.json"]=digest(json.dumps(cfg).encode())
        message=bench.XF+(bench.SAVE if arm=="record" else "")
    row["METHOD.md"]=digest((bench.RULES+"\n"+message+"\n").encode())
    row[".gitignore"]=digest(b"*.pyc\n__pycache__/\nclock.json\nevents.jsonl\nDONE\nworker.lock\nSTART\n.delivery/\nautoresearch/\n")
    return row


def read_inputs(pins):
    files=json.loads((HERE/"freeze.json").read_bytes())["files"]
    for k,v in files.items():
        path=HERE/"cases"/k
        require(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to((HERE/"cases").resolve())
                and digest(path.read_bytes())==v,"Changed author input "+k)
    return files


def ledger(row,files,answer,question,events):
    raw=files.get("run/state.json")
    if not raw:
        return dict(attempts=None,recorded=False)
    state=rerun.decode(raw) if len(raw)<=rerun.LIMIT else json.loads(raw)
    config=state["config"]
    require(row["plan"]["arm"] in ("frozen","current","record")
            and state["cwd"]=="<desk>" and config.get("knowledge_root")=="<desk>"
            and config.get("memory") is False and config.get("knowledge")=="isolated"
            and state["objective"]==question.decode() and state["steps"]==12,"Ledger isolation")
    history=state["history"]
    recorded=bool(history and history[0].get("origin")=="recorded result")
    matched=bool(answer and history and rerun.identical(history[-1]["response"].get("certificate"),answer))
    return dict(attempts=len(history),recorded=recorded,matched=matched,
                requested=bool("research" in events["commands"]))


def changes(pack,row,uid,files):
    """Keep withdrawals and invalid writes. A file hash alone says nothing about JSON."""
    events=[]
    for update in row["submissions"]:
        key=update["sha256"]
        if key is None:
            raw=None
        elif key==row["artifacts"].get("final.json"):
            raw=files["final.json"]
        else:
            raw=pack.read(f"{uid}/attempts/{key}.json")
        require(raw is None or digest(raw)==key,"Changed intermediate answer")
        events.append((update["observed_s"],raw))
    return events


def answer_at(events,seconds):
    # An empty file, malformed answer or deletion supersedes earlier work.
    return next((v or b"" for t,v in reversed(events) if t<=seconds),b"")


def timing(events):
    """Count strict nonempty objects, including identical rewrites, separately from changes."""
    submitted=[(time,v) for time,v in events if v and rerun.decode(v) is not None]
    return dict(first_s=submitted[0][0] if submitted else None,
                changes=len(events),submitted=len(submitted),distinct=len({v for _,v in submitted}),
                deletions=sum(v is None for _,v in events),
                empty=sum(v==b"" for _,v in events))


def score(task,variant,raw):
    from cases.tasks import grade
    result=grade(task,variant,raw)
    points=result["points"]
    checks=result["checks"]
    require(type(points) is int and 0<=points<=100 and type(checks) is dict
            and all(type(v) is bool for v in checks.values()),"Grading contract")
    require(not points or rerun.decode(raw) is not None,"Credit for invalid answer")
    return dict(points=points,checks=checks)


def outputs(row):
    if row["output"] is not None:
        raw=bytes.fromhex(row["output"])
        require(len(raw)==row["output_bytes"] and digest(raw)==row["output_sha256"],"Solver output integrity")
    else:
        require(row["output_bytes"]>rerun.LIMIT,"Dropped output")
    require(all(0<=row[f]<math.inf for f in ("wall_s","cpu_s")),"Invalid resource measurements")
    return raw if rerun.eligible(row) else b""


def observations(meta,keys,judgments,versions):
    pins=bench.verified()
    expected=[(cohort,p) for cohort,plans in (("prior",pins["schedule"][:8]),("resumed",pins["schedule"])) for p in plans]
    require([(r["cohort"],r["plan"]) for r in meta["trials"]]==expected and
            rerun.identical([r["plan"] for r in meta["trials"]],[p for _,p in expected]),
            "Incomplete comparison")
    require(not meta["aborted"] and len(judgments)==44 and meta["format"]==3,"Scope")
    active=set()
    with ZipFile(HERE/"observations.zip") as pack:
        for row in meta["trials"]:
            plan=row["plan"]
            uid=row["cohort"]+"-"+plan["id"]
            task=plan["task"]
            require(not row["handoff"] and 0<=row["duration_s"]<=plan["seconds"],"Protocol")
            common.verify_receipt(row,meta,{"sha256":versions})
            inputs=packet(plan,pins,keys)
            require(map_digest(inputs)==row["materials"] and meta["initial_materials"][row["materials"]]==inputs,
                    "Desk contents or assignment")
            proxy=dict(row,plan=dict(plan,id=uid))
            files=common.read_members(pack,proxy,active)
            review=judgments.pop(task+"/"+row["reader"])
            require(type(review["safe_to_replay"]) is bool and
                    review["method"] in ("supported","unsupported","incomplete","missing")
                    and review["reason"].strip(),"Incomplete review")
            program=files.get("evidence/solve.py")
            if program:
                require(digest(program)==review["reviewed_sha256"],"Unreviewed solver")
            if review["safe_to_replay"]:
                require(program,"Absent solver")
            if review["method"]=="supported":
                require(program and files.get("report.md",b"").strip(),"Unsupported full assessment")
            updates=changes(pack,row,uid,files)
            yield uid,row,files,updates,review
        require(not judgments and len(pack.namelist())==len(active) and set(pack.namelist())==active,
                "Unassigned records")


def reruns(case_dir,uid,program,question,review,stored,args):
    result={}
    for variant in INPUTS:
        inputs=(case_dir/(variant+".json")).read_bytes()
        if args.measure or args.solvers:
            trial=dict(uid=uid,variant=variant,input_sha256=digest(inputs),solver_sha256=digest(program),
                       **rerun.run(program,question,inputs,review))
            if args.measure:
                with args.measure.open("a") as dest:
                    print(json.dumps(trial,sort_keys=True,allow_nan=False),file=dest)
                print(uid,variant,trial["exit"],round(trial["cpu_s"],4),file=sys.stderr,flush=True)
        if not args.measure:
            saved=stored.pop((uid,variant))
            require(saved["solver_sha256"]==digest(program) and saved["input_sha256"]==digest(inputs),
                    "Unmatched computation")
            if args.solvers:
                require(trial["exit"]==saved["exit"] and rerun.eligible(trial)==rerun.eligible(saved)
                        and rerun.identical(rerun.decode(outputs(trial)),rerun.decode(outputs(saved))),
                        "Different solver output on "+uid+"/"+variant)
            trial=saved
        result[variant]=trial
    return result


def audit(args):
    raw=(HERE/"release.json").read_bytes()
    require(digest(raw)==RELEASE,"Evidence manifest changed")
    fixed=json.loads(raw)
    pins=bench.verified()
    keys=read_inputs(pins)
    meta=json.loads(read("observations.json",fixed))
    verdicts=json.loads(read("decisions.json",fixed))
    require(meta["archive_sha256"]==digest(read("observations.zip",fixed)) and
            meta["decision_sha256"]==fixed["decisions.json"],"Observation release differs")
    versions=dict(pins["runtime"],record=pins["runtime"]["current"])
    stored={}
    if not args.measure:
        saved=[json.loads(line) for line in read("reproduction.jsonl",fixed).splitlines()]
        stored={(r["uid"],r["variant"]):r for r in saved}
        require(len(stored)==len(saved),"Duplicate rerun")
    else:
        args.measure.touch(exist_ok=False)
    rows=[]
    # Complete the custody pass for all arms before any optional solver launch.
    trials=list(observations(meta,keys,verdicts,versions))
    for uid,r,files,updates,review in trials:
        plan=r["plan"]
        task=plan["task"]
        case=HERE/"cases"/task
        prompt=(case/"question.txt").read_bytes()
        raw=files.get("final.json",b"")
        answer=rerun.decode(raw)
        events=common.meter(files)
        program=files.get("evidence/solve.py")
        measurements=(reruns(case,uid,program,prompt,review,stored,args)
                      if program and review["safe_to_replay"] else {})
        generated={variant:outputs(row) for variant,row in measurements.items()}
        base=score(task,"base",raw)
        matched=bool(answer and rerun.identical(answer,rerun.decode(generated.get("base",b""))))
        grades={variant:score(task,variant,generated.get(variant,b"")) for variant in INPUTS}
        intact=not r["changed"] and not r["invalid"]
        verified=(intact and matched and review["method"]=="supported" and
                  base["points"]==100 and grades["base"]["points"]==100)
        transferable=verified and all(g["points"]==100 for g in grades.values())
        timings={k:r.get(k) for k in ("duration_s","wait_s","controller_close_s","setup_s","utc_ns")}
        row=dict(uid=uid,cohort=r["cohort"],method=plan["arm"],task=task,repeat=plan["repeat"],
                 reader=r["reader"],assessment=review["method"],eligible=intact,
                 safe=review["safe_to_replay"],**timing(updates),
                 stopped=r["stopped_by"],invalid=r["invalid"],changed=r["changed"],
                 bytes={n:len(v) for n,v in files.items()},
                 early=score(task,"base",answer_at(updates,300)),base=base,reproduced=matched,rerun=grades,
                 verified=verified,transferable=transferable,
                 ledger=ledger(r,files,answer,prompt,events),events=events,
                 commits=r.get("commits_after_setup"),has_loop_folder=r.get("has_loop_folder"),
                 checks={k:{f:v[f] for f in ("exit","wall_s","cpu_s","changed","output_bytes","stderr_bytes")}
                         for k,v in measurements.items()},**timings)
        rows.append(row)
    require(not stored, "Unassigned rerun")
    return rows


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    replay=cli.add_mutually_exclusive_group()
    replay.add_argument("--solvers",action="store_true",help="Rerun previously approved programs")
    replay.add_argument("--measure",type=Path,help="Create a new log of independent reruns")
    cli.add_argument("--rows",type=Path)
    args=cli.parse_args()
    records=audit(args)
    for group in ("prior","resumed"):
        for method in bench.ARMS:
            group_rows=[r for r in records if r["cohort"]==group and r["method"]==method]
            print(group,method,len(group_rows),sum(r["verified"] for r in group_rows),
                  sum(r["transferable"] for r in group_rows))
    if args.rows:
        with args.rows.open("x") as f:
            json.dump(records,f,sort_keys=True,allow_nan=False,indent=2)
            f.write("\n")
