"""Register, stage and time the open questions without granting access to grades."""
import argparse
import json
from pathlib import Path
import random
import shutil
import sys
import time

HERE=Path(__file__).resolve().parent
EVAL=HERE.parents[1]
sys.path.insert(0,str(EVAL.parent))
from evaluation.frontiers.continuations import bench as prior

stage,desks,work=prior.stage,prior.desks,prior.work
ARMS=("native","frozen","current","record","auto")
TASKS=("math","physics","engineering")
CLOCK,FIRST=2700,900
ENGINE="775d0241d22a829c0e5b4049461d1e99e85df94f"
DIGEST="d16e5e41c6ddcd031b844861e1cffa4fd9fdd2208087f418cb0629e06816b6b8"
RULES=(prior.RULES.replace("1800 seconds",f"{CLOCK} seconds")
       .replace("at 600 seconds",f"at {FIRST} seconds")
       .replace("The folder support/ contains the public baseline.",
                "The question includes the available background. Stay offline."))
XF="""Use the supplied X Factor skill at engine/.agents/skills/x-factor/SKILL.md.
Setup is complete and autonomous. Your choice of how to conduct the investigation.
If you use the ledger, use an isolated run with """+prior.FLAGS+"""
The registered checker tests the file manifest and leaves scientific assessment pending.
Preserve the scientific files even if registration fails. Prefix all commands below
with python3 -B -S work.py run."""
RECORD=XF+"""
Also register the final report and evidence. After writing the scientific files run
python3 -B -S public.py --entry
python3 -B -S engine/research --record reply.json """+prior.FLAGS+"""
If you already started your run use python3 -B -S public.py --entry REQUEST_ID
and python3 -B -S engine/xfactor.py submit run reply.json --next instead."""
METHODS=dict(prior.METHODS,frozen=XF,candidate=XF,record=RECORD)


def matrix():
    rng=random.Random(621844)
    # Coprime cycles keep each group of five balanced and visit every pairing.
    order=list(ARMS)
    rng.shuffle(order)
    block=[(TASKS[i%len(TASKS)],order[i%len(order)]) for i in range(len(order)*len(TASKS))]
    block.insert(0,("math","mathrsi"))
    rows=[]
    for repeat in (1,2):
        for task,arm in block if repeat==1 else reversed(block):
            key=desks.digest(f"open-followups:{task}:{arm}:{repeat}".encode())[:12]
            rows.append(dict(id=key,task=task,arm=arm,repeat=repeat,
                             seconds=CLOCK,first=FIRST,cpu=work.CPU))
    return rows


def digest(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Invalid input {path.name}")
    return desks.digest(path.read_bytes())


def inputs(task):
    if task not in TASKS:
        raise ValueError("Unknown problem")
    return ["question.md"]+(["observations.json"] if task=="physics" else [])


def question(task):
    """Disclose the exact field thresholds equally, keeping review instructions separate."""
    section={"math":"Mathematics","physics":"Physics","engineering":"Engineering"}[task]
    original=(HERE/task/"question.md").read_bytes()
    body=(HERE/"assessment.md").read_text().split("### "+section+"\n",1)[1].split("\n### ",1)[0]
    if body.count("* Level ")!=3:
        raise ValueError("Missing milestones")
    return original+b"\n## Progress milestones\n\n"+body.strip().encode()+b"\n"


def commitment():
    old=prior.pins()
    files=[*old["controller"],"frontiers/continuations/pins.json",
           "frontiers/followups/bench.py","frontiers/followups/protocol.md",
           "frontiers/followups/assessment.md","frontiers/followups/controls.py"]
    return dict(schedule=matrix(), questions={t:desks.digest(question(t)) for t in TASKS},
                engines=dict(frozen=old["engines"]["frozen"],current=DIGEST,record=DIGEST),
                revisions=dict(frozen=old["revisions"]["frozen"],current=ENGINE,record=ENGINE),
                controller={name:digest(EVAL/name) for name in files},
                inputs={task:{name:digest(HERE/task/name) for name in inputs(task)} for task in TASKS})


def pins():
    record=json.loads((HERE/"pins.json").read_bytes())
    if commitment()!=record:
        raise ValueError("Changed schedule, instrument or evidence")
    return record


def config(task):
    names=["public.py","work.py","participant.py","task.txt"]
    if task=="physics":
        names.append("support/observations.json")
    return dict(verifier=["python3","-B","-S","public.py","--record"],
                evidence_files=names,memory=False,live_research=True)


def prepare(store,row,source,record):
    task,arm=row["task"],row["arm"]
    if row not in record["schedule"]:
        raise ValueError("Unknown assignment")
    desk=stage.create(store,row)
    (desk/"build").mkdir()
    for name,expected in record["inputs"][task].items():
        origin=HERE/task/name
        if digest(origin)!=expected:
            raise ValueError("Changed input")
        dest=desk/"task.txt" if name=="question.md" else desk/"support"/name
        dest.parent.mkdir(exist_ok=True)
        if name=="question.md":
            dest.write_bytes(question(task))
        else:
            shutil.copy2(origin,dest)
    for src in (prior.HERE/"work.py",prior.HERE/"public.py",desks.HERE/"participant.py"):
        shutil.copy2(src,desk/src.name)
    if arm=="mathrsi":
        prior.inputs(source,desk/"method",prior.pins()["mathrsi"]["files"])
    stage_arm="candidate" if arm=="current" else arm
    hashes=dict(record["engines"],candidate=DIGEST)
    method=stage.prepare(desk,dict(row,arm=stage_arm),source,hashes,METHODS,config=config(task))
    initial=stage.publish(desk,row,RULES+"\n\n"+method,private=[store],ignored="build/\nCLOSED\n")
    audit(row,initial,record)
    return desk,initial


def audit(row,initial,record):
    """Reconstruct all on-desk hashes from the pinned inputs, including method and setup."""
    task,arm=row["task"],row["arm"]
    if row not in record["schedule"]:
        raise ValueError("Unknown trial")
    expected={"support/"+name:sha for name,sha in record["inputs"][task].items() if name!="question.md"}
    expected["task.txt"]=record["questions"][task]
    for src in (prior.HERE/"work.py",prior.HERE/"public.py",desks.HERE/"participant.py"):
        expected[src.name]=digest(src)
    method=METHODS["candidate" if arm=="current" else arm]
    expected["METHOD.md"]=desks.digest((RULES+"\n\n"+method+"\n").encode())
    ignored="*.pyc\n__pycache__/\nclock.json\nevents.jsonl\nDONE\nworker.lock\nSTART\n.delivery/\nautoresearch/\nbuild/\nCLOSED\n"
    expected[".gitignore"]=desks.digest(ignored.encode())
    if arm in record["engines"]:
        runtime={k.removeprefix("engine/"):v for k,v in initial.items() if k.startswith("engine/")}
        if stage.digest_map(runtime)!=record["engines"][arm]:
            raise ValueError("Wrong or incomplete runtime")
        expected.update({"engine/"+k:v for k,v in runtime.items()})
        expected["config.json"]=desks.digest(json.dumps(config(task)).encode())
    elif arm=="mathrsi":
        expected.update({"method/"+k:v for k,v in prior.pins()["mathrsi"]["files"].items()})
    elif arm=="auto":
        for item in json.loads((desks.ARCHIVE/"baseline.json").read_bytes())["files"]:
            name=item["path"].removeprefix(".agents/skills/autoresearch/")
            expected["method/"+name]=item["sha256"]
    if expected!=initial:
        raise ValueError("Wrong files, method or support on desk")


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("id",nargs="?")
    cli.add_argument("--store",type=Path)
    cli.add_argument("--source",type=Path)
    cli.add_argument("--recover",action="store_true")
    args=cli.parse_args()
    record=pins()
    if not args.id:
        print(json.dumps(record["schedule"],indent=2))
        return
    row=next((r for r in record["schedule"] if r["id"]==args.id),None)
    if not row or not args.store:
        cli.error("Use a scheduled ID and a separate store")
    store=args.store.resolve()
    if args.recover:
        prior.recover(store,row)
        return
    if row["arm"]!="native" and not args.source:
        cli.error("Supply a pinned source")
    start=time.monotonic()
    desk,initial=prepare(store,row,args.source,record)
    print("Prepared",row["id"],flush=True)
    prior.observe(store,row,desk,initial,time.monotonic()-start)
    print("Closed",row["id"],flush=True)


if __name__=="__main__":
    main()
