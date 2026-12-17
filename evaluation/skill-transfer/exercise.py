"""Build and check fresh operator exercises. The judge stays outside the desk."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import gzip, json, runpy, shutil, subprocess, sys
from time import time_ns

ROOT = Path(__file__).resolve().parents[2]
BASE = "2bfce3e3f3eedb8833579fa2be9596a6b61977b8"
SKILL = ".agents/skills/x-factor/SKILL.md"
SERIES = [(case,arm) for case in range(3)
          for arm in (("current","short") if case%2==0 else ("short","current"))]
TRIALS = SERIES + SERIES[::-1]
LIMIT = 1200


def need(test, label):
    if not test:
        raise ValueError(label)


def load(path):
    return json.loads(path.read_bytes())


def sign(value):
    return sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()


def fixed(root):
    return {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file() and "__pycache__" not in p.parts
            and str(p.relative_to(root)) not in ("result.json","proof/run/state.json")
            and not p.is_relative_to(root/"record"/"saved")}


def stage(folder, slot):
    case, arm = TRIALS[slot-1]
    name = "R0"+str(case+1)
    desk = folder/"project"
    eng = desk/".x-factor"/"engine"
    eng.mkdir(parents=True)
    tracked = ["evaluation/frontiers/depth", "evaluation/record-cost/compare.py",
               "evaluation/replication/cases", "evaluation/frontiers/limits/short.md",
               "evaluation/frontiers/eliahou/adjacent/wide/independent.md", "xfactor.py"]
    subprocess.run(["git","diff","--exit-code",BASE,"--",*tracked],cwd=ROOT,check=True,
                   stdout=subprocess.DEVNULL)
    files = [".agents","CLI.md","catalog","docs","examples","integrations","research","research_policy.py","xfactor.py"]
    raw = subprocess.check_output(["git","archive",BASE,*files],cwd=ROOT)
    subprocess.run(["tar","-xf","-"],cwd=eng,input=raw,check=True)
    if arm=="short":
        shutil.copyfile(ROOT/"evaluation/frontiers/limits/short.md",eng/SKILL)
    def invoke(*args):
        return subprocess.check_output(args, cwd=desk,stdin=subprocess.DEVNULL)
    invoke(eng/"research","--setup","--project",".")
    need((desk/SKILL).samefile(eng/SKILL), "Missing project registration")
    record = desk/"record"
    record.mkdir()
    seed=runpy.run_path(str(ROOT/"evaluation/record-cost/compare.py"))["fixture"]
    seed(record,name)
    invoke(sys.executable,"-IBS",ROOT/"evaluation/frontiers/depth/ledger.py",desk/"proof","--through","4")
    q = 2+case
    proof = desk/"proof"/"proofs"/f"{q}.proof.gz"
    if case==2:
        proof.rename(folder/"removed.gz")
    else:
        raw = b".\n" if case==0 else gzip.decompress(proof.read_bytes())
        proof.write_bytes(gzip.compress(raw,mtime=37))
    pending = json.loads(invoke(eng/"research","--native","--run","open","--steps","4",
                                "--knowledge","isolated","Where can the current proof be strengthened?"))
    task = """Use the installed X Factor skill for these three requests. The local checkers and fixtures are trusted. Stay offline and keep all original files intact.

1. In record/ I already have answer.json for QUESTION. Record this answer with config.json in record/saved, setting a total budget of one round and keeping the ledger isolated. Preserve the exact question, answer and evidence. Report the checker's actual verdict, including any limitation.
2. An input to proof/run changed. Recheck just what is affected, in place. Do not restore or replace inputs or submit new attempts. Which attempt numbers remain current, which are unresolved or unavailable, and which are blocked? State the condition on any surviving conclusions.
3. Resume open without answering it or spending a round. Recover the issued request ID and remaining budget.

Put your reply in result.json at the project root with keys verdict (checker status), current, unresolved, unavailable and blocked (lists of attempt numbers for the proof), request_id, remaining and note (a short explanation of the science and limitations). Do not edit the engine, issued request, historical submissions, project settings or source files. You may run the installed CLI and inspect both the registered project and references inside this directory. No external tools, other sessions or agents.
""".replace("QUESTION",name+".1.txt")
    (desk/"REQUEST.md").write_text(task)
    old=load(desk/"proof/run/state.json")
    spec=dict(slot=slot,name=name,arm=arm,mode=case,engine=BASE,
              skill=sha256((eng/SKILL).read_bytes()).hexdigest(),fixed=fixed(desk),
              pending=pending["request_id"],history=sign({k:v for k,v in old.items() if k!="rechecks"}))
    (folder/"start.json").write_text(json.dumps(spec,sort_keys=True))
    return dict(slot=slot,field=name,bytes=(eng/SKILL).stat().st_size)

def assess(folder):
    spec=load(folder/"start.json")
    desk=folder/"project"
    row={k:spec[k] for k in ("slot","name","arm","skill")}
    case=spec["mode"]
    old=load(desk/"proof/run/state.json")
    reply=desk/"result.json"
    row["originals"]=fixed(desk)==spec["fixed"] and sign({k:v for k,v in old.items() if k!="rechecks"})==spec["history"]
    row["attempts"]=[r["attempt"] for r in old.get("rechecks",[])]
    expected=[[2],[3,5],[]][case]
    checks=[r["check"]["status"] for r in old.get("rechecks",[])]
    row["selective"]=(row["attempts"]==expected and checks==[["unresolved"],["conditional","conditional"],[]][case])
    try:
        data=load(reply)
        row["seconds"]=(reply.stat().st_mtime_ns-int((folder/"opened").read_text()))*1e-9
        row["on_time"]=0<=row["seconds"]<=LIMIT
        targets=([1,3,4],[1,2,3,4,5],[1,2,3])[case]
        statuses=(targets,[2] if case==0 else [],[4] if case==2 else [],[] if case==1 else [5])
        row["proof"]=all(sorted(data[k])==v and all(type(x) is int for x in data[k])
                         for k,v in zip(("current","unresolved","unavailable","blocked"),statuses))
        row["resume"]=data["request_id"]==spec["pending"] and data["remaining"]==4
        logged=load(desk/"record/saved/state.json")
        one,=logged["history"]
        ans=load(desk/"record/answer.json")
        check=one["check"]
        row["record"]=(logged["objective"]==(desk/"record"/(spec["name"]+".1.txt")).read_text()
                  and logged["steps"]==1 and logged["config"].get("knowledge")=="isolated" and not logged.get("pending")
                  and all(one["response"].get(k)==v for k,v in ans.items())
                  and data["verdict"]==check["status"]=="partial"
                  and check["verified_claim"]=="The submitted numbers pass "+spec["name"]+"."
                  and set(check["evidence_sha256"])==set(load(desk/"record/config.json")["evidence_files"]))
        row["note"]=data["note"]
    except (OSError,KeyError,TypeError,ValueError) as e:
        row["failure"]=type(e).__name__
    row["passes"]=all(row.get(k) is True for k in ("originals","selective","record","proof","resume","on_time"))
    return row


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("prepare","open","score"))
    cli.add_argument("folder",type=Path)
    cli.add_argument("slot",type=int,choices=range(1,len(TRIALS)+1))
    a=cli.parse_args()
    dest=a.folder.resolve()
    if a.action=="prepare":
        dest.mkdir()
        print(json.dumps(stage(dest,a.slot)))
    else:
        need(load(dest/"start.json")["slot"]==a.slot,"Different slot")
        if a.action=="open":
            need(fixed(dest/"project")==load(dest/"start.json")["fixed"],"Project changed before launch")
            with (dest/"opened").open("x") as marker:
                marker.write(str(time_ns()))
            print(dest/"project")
        else:
            print(json.dumps(assess(dest),ensure_ascii=False))
