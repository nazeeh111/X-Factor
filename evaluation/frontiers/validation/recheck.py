"""Recompute the measured intervals and challenge selection without launching a search."""
from argparse import ArgumentParser
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from scope import ROOT, CHECKED, EQUAL, ORIGINAL, SCHEDULE, snapshots, groups, repeat_schedule
from scope import INDEPENDENT, repeat_independent, FOLLOWUPS, repeat_math


def need(ok,message):
    if not ok:
        raise ValueError(message)


def workload(history, path, trees):
    runs=json.loads((HERE/path).read_bytes())
    core={"discovery","paper","recall","replay","replication","scheduling","verification"}
    repeated={"cube221 (balanced)","cube221 (large)"}
    if path=="runs.json":
        repeated.update({"cube221 (controls)","cube223 (first)","cube223 (second)","cube225"})
    else:
        repeated.update({"cube221-independent","cube220"})
        core.add("cube-review")
    need(len(runs)==3,"Missing build")
    jobs=set()
    need(len({r["commit"] for r in runs})==len({r["jobs"][0]["run"] for r in runs})==3,
         "Duplicate build")
    for i,run in enumerate(runs):
        if history:
            source,_=snapshots(ROOT,run["commit"])
            need(trees.items() <= source.items(),"Alleged repetition on different sources")
        elapsed=proofs=0
        records=run["jobs"]
        if path=="followup.json" and i==2:
            core.add("cube219")
        need(len(records)==len(core | repeated) and len({r["run"] for r in records})==1,
             "Mixed or missing jobs")
        need({r["name"] for r in records}==core | repeated, "Unexpected jobs")
        for row in records:
            def stamp(name):
                # GitHub logs are UTC. Retain integer millisecond precision throughout.
                need(row[name].endswith("Z"),"Expected UTC timestamps")
                return datetime.strptime(row[name][:23],"%Y-%m-%dT%H:%M:%S.%f")
            seconds=(stamp("last")-stamp("first")).total_seconds()
            need(row["job"] not in jobs and seconds==row["elapsed"] and seconds>0 and not row.get("incomplete"),
                 "Different time span")
            jobs.add(row["job"])
            millis=round(1000*seconds)
            elapsed+=millis
            if row["name"] in repeated:
                proofs+=millis
        print(run["commit"][:7],elapsed/1000,proofs/1000)


def unequal(history):
    rows=json.loads((HERE/"unequal.json").read_bytes())
    for key in ("id","head_sha","run_id"):
        need(len(rows)==len({r[key] for r in rows})==3,"Missing or repeated build")
    total=0
    for row in rows:
        if history:
            trees,_=snapshots(ROOT,row["head_sha"])
            need(trees==CHECKED,"Different unequal-layer inputs")
        step,=row["steps"]
        need(row["name"]=="cube219" and step["name"]==
             "Check the six-face orbits and rebuild the full unequal-layer search"
             and step["conclusion"]==row["conclusion"]=="success","Unsuccessful replay")
        def stamp(source, key):
            return datetime.strptime(source[key],"%Y-%m-%dT%H:%M:%SZ")
        start,end=stamp(step,"started_at"),stamp(step,"completed_at")
        need(stamp(row,"started_at")<=start<end<=stamp(row,"completed_at")
             and step["seconds"]==(end-start).total_seconds(),"Wrong interval")
        total+=step["seconds"]
    print("Three unequal-layer steps took",total,"seconds.")


def independent(history):
    kind = "pull_request/synchronize"
    clean = dict(CHECKED, **INDEPENDENT)
    for name, expected in INDEPENDENT.items():
        row = json.loads((HERE / (name + ".json")).read_bytes())
        step = row["steps"][-1]
        need(row["tree"] == expected and row["conclusion"] == step["conclusion"] == "success",
             "Different or unsuccessful independent search")
        need(row["url"] == f"https://github.com/nazeeh111/X-Factor/actions/runs/{row['run']}/job/{row['job']}",
             "Wrong reproduction link")
        seconds = (datetime.strptime(step["end"], "%Y-%m-%dT%H:%M:%SZ") -
                   datetime.strptime(step["start"], "%Y-%m-%dT%H:%M:%SZ")).total_seconds()
        need(seconds > 0 and step["seconds"] == seconds, "Wrong duration")
        if history:
            found, _ = snapshots(ROOT, row["head"], independent=True)
            need(not repeat_independent(name, found, set(), kind), "Mismatched dependency tree")
        need(not repeat_independent(name, clean, set(), kind), "Identical trees")
        for item in ("cube", "cube225", "cube223", "cube221", name):
            need(repeat_independent(name, clean, {item}, kind)
                 and repeat_independent(name, {**clean, item:"0"*40}, set(), kind)
                 and repeat_independent(name, {k:v for k,v in clean.items() if k!=item}, set(), kind),
                 "Unverified independent proof input")
        for event in ("", "push/", "workflow_dispatch/", "pull_request/opened"):
            need(repeat_independent(name, clean, set(), event), "Unverified release")
        print(name, "fresh search", int(seconds), "elapsed seconds")


def scheduling(history):
    rows = json.loads((HERE / "scheduling.json").read_bytes())
    need(len(rows)==3 and all(len({r[k] for r in rows})==3 for k in ("commit","run","job")),
         "Different independent cost runs required")
    for row in rows:
        if history:
            trees, _ = snapshots(ROOT, row["commit"], schedule=True)
            need(trees==SCHEDULE, "Different scheduling inputs")
        elapsed = [datetime.strptime(row[k], "%Y-%m-%dT%H:%M:%SZ") for k in ("start","end")]
        need(row["conclusion"]=="success" and row["name"]==
             "Reconstruct the independent cost search and check every split against the four premises"
             and (elapsed[1]-elapsed[0]).total_seconds()==row["seconds"]>0, "Unverified timing")
    kind = "pull_request/synchronize"
    need(not repeat_schedule(SCHEDULE,set(),kind), "Clean, repeated scheduling inputs")
    for name in SCHEDULE:
        need(repeat_schedule({**SCHEDULE,name:"0"*40},set(),kind)
             and repeat_schedule({p:h for p,h in SCHEDULE.items() if p!=name},set(),kind)
             and repeat_schedule(SCHEDULE,{name},kind), "Changed scheduling input")
    for event in ("push/", "workflow_dispatch/", "pull_request/opened", "pull_request/ready_for_review", ""):
        need(repeat_schedule(SCHEDULE,set(),event), "Unverified release")
    print("Three scheduling steps took",sum(r["seconds"] for r in rows),"seconds.")


def mathematical_replay(history):
    item=json.loads((HERE/"math.json").read_bytes())
    need(item["inputs"]==FOLLOWUPS and item["conclusion"]=="success","Wrong mathematical inputs")
    need(item["url"]==f"https://github.com/nazeeh111/X-Factor/actions/runs/{item['run']}/job/{item['job']}",
         "Wrong mathematical replay link")
    for step in item["steps"]:
        duration=(datetime.fromisoformat(step["end"][:-1])-datetime.fromisoformat(step["start"][:-1]))
        need(step["conclusion"]=="success" and duration.total_seconds()==step["seconds"]>0,"Bad time")
    if history:
        found,_=snapshots(ROOT,item["head"],math=True)
        need(found==FOLLOWUPS,"Missing mathematical input")
    event="pull_request/synchronize"
    need(not repeat_math(FOLLOWUPS,set(),event),"Wrong scope for unchanged input")
    for key in FOLLOWUPS:
        need(repeat_math(FOLLOWUPS,{key},event) and repeat_math({**FOLLOWUPS,key:"0"*40},set(),event)
             and repeat_math({k:v for k,v in FOLLOWUPS.items() if k!=key},set(),event),"Missed change")
    for other in ("","push/","workflow_dispatch/","pull_request/opened","pull_request/ready_for_review"):
        need(repeat_math(FOLLOWUPS,set(),other),"Wrong release scope")
    print("Fresh mathematical replay",item["steps"][-1]["seconds"],"elapsed seconds")


def controls():
    event="pull_request/synchronize"
    names=("cube225","cube223","cube221","cube220","cube219")
    def expect(trees,dirty,kind,full):
        answer=groups(trees,dirty,kind)
        need(set(answer)==set(names) and {k for k in names if answer[k]}==set(full),"Wrong scope")
    expect(CHECKED,set(),event,())
    for i,name in enumerate(("cube",)+names):
        repeat=names[max(0,i-1):]
        expect({**CHECKED,name:"0"*40},set(),event,repeat)
        expect({k:v for k,v in CHECKED.items() if k!=name},set(),event,repeat)
        expect(CHECKED,{name},event,repeat)
    for trigger in ("push/","workflow_dispatch/","pull_request/opened","pull_request/reopened",
                    "pull_request/ready_for_review",""):
        expect(CHECKED,set(),trigger,names)
    print("Twenty-five checks of changed trees, local edits and event boundaries passed.")


def checkout():
    """Check Git observations, including files hidden by ignore rules."""
    with TemporaryDirectory() as dest:
        root=Path(dest)
        def git(*args):
            return subprocess.check_output(["git","-C",root,*args])
        git("init","-q")
        folders={}
        for name in CHECKED:
            folder=folders[name]=root/"evaluation/frontiers"/name
            folder.mkdir(parents=True)
            (folder/"proof").write_text(name)
        (root/".gitignore").write_text("*.hpp\n")
        git("add","--force",".")
        tree=git("write-tree").decode().strip()
        found,dirty=snapshots(root,tree)
        need(found=={k:git("rev-parse",tree+":evaluation/frontiers/"+k).decode().strip()
                     for k in CHECKED},"Wrong tree selection")
        # An unborn branch reports staged files. Point it at a local temporary commit.
        commit=git("-c","user.name=Fixture","-c","user.email=test@example.invalid",
                   "commit-tree",tree,"-m","proof fixtures").decode().strip()
        git("update-ref","HEAD",commit)
        need(snapshots(root)==(found,set()),"Clean checkout reported dirty")
        (folders["cube221"]/"proof").write_text("edited")
        (folders["cube223"]/"new").write_text("new")
        (folders["cube225"]/"old.hpp").write_text("ignored")
        need(snapshots(root)==(found,{"cube221","cube223","cube225"}),"Missed local changes")
        git("add","evaluation/frontiers/cube221/proof")
        need("cube221" in snapshots(root)[1],"Missed staged modification")
        print("Git trees, tracked, untracked, ignored and staged controls passed.")


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--history",action="store_true",
                        help="also reconstruct the historical Git trees in a full clone")
    controls()
    checkout()
    history=parser.parse_args().history
    workload(history,"runs.json",ORIGINAL)
    workload(history,"followup.json",EQUAL)
    unequal(history)
    independent(history)
    scheduling(history)
    mathematical_replay(history)
