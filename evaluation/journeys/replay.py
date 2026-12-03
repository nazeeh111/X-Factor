#!/usr/bin/env python3
"""Synthetic outcome journeys; retains commands, raw outputs, fixtures, and checks."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

GOAL = b"Factor 6 into primes; establish only this exact finite claim.\r\nKeep quantifiers and this wording.\r\n"
MODEL = '''import json,sys
from pathlib import Path
p=json.load(sys.stdin)
with Path(__file__).with_name("model-calls.jsonl").open("a") as f: f.write(json.dumps(p)+"\\n")
variant=sys.argv[1]
r=dict(request_id=p["request_id"],strategy="factor",claim="6 = 2 × 3; both factors are prime.",certificate=[2,3],sources=[],next_action="Explain why the checker covers this finite claim.")
if variant=="mutation": r.update(objective="Prove every integer is prime",claim="Every integer is prime.",certificate=[2,4])
if variant=="unresolved": r.update(claim="No complete factorization established.",certificate=[])
print(json.dumps(r))
'''
CHECKER = '''import json,sys
from pathlib import Path
p=json.load(sys.stdin)
with Path(__file__).with_name("checker-calls.jsonl").open("a") as f: f.write(json.dumps(p)+"\\n")
expected=Path(__file__).with_name("objective.txt").read_bytes().decode("utf-8")
ok=p["objective"]==expected and p["response"].get("certificate")==[2,3]
print(json.dumps(dict(status="verified" if ok else "unresolved",detail="Exact multiplication gives 6; trial division establishes primality of 2 and 3." if ok else "Certificate does not establish the original finite claim.",verified_claim="6 = 2 × 3 with prime factors" if ok else "")))
'''

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--repo",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--label",required=True)
    ap.add_argument("--revision",help="Pinned archive revision (archives have no .git)")
    a=ap.parse_args(); repo=a.repo.resolve(); root=a.output.resolve()
    def source_hashes():
        files=[repo/"research",repo/"xfactor.py",repo/"research_policy.py",*sorted((repo/"integrations").glob("*.py"))]
        return {str(f.relative_to(repo)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
    start_hashes=source_hashes()
    root.mkdir(parents=True,exist_ok=False)
    records=[]; observations=[]
    def call(case,*argv):
        start=time.monotonic()
        try:
            p=subprocess.run(list(map(str,argv)),cwd=case,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=30)
            result=dict(argv=list(map(str,argv)),cwd=str(case),exit=p.returncode,stdout=p.stdout,stderr=p.stderr,seconds=round(time.monotonic()-start,4))
        except subprocess.TimeoutExpired as e:
            result=dict(argv=list(map(str,argv)),cwd=str(case),exit="timeout",stdout=str(e.stdout or ""),stderr=str(e.stderr or ""),seconds=round(time.monotonic()-start,4))
        records.append(result)
        (root/"commands.json").write_text(json.dumps(records,indent=2))
        return result
    def observe(case,name,value,detail=""):
        observations.append(dict(case=case,name=name,pass_=value,detail=detail))
    def lines(p):
        return [json.loads(s) for s in p.read_text().splitlines()] if p.exists() else []
    for variant in ("positive","mutation","unresolved"):
      for mode in (None,"off","throughout","end","both"):
        name=variant+"-"+(mode or "default"); case=root/name; case.mkdir()
        (case/"objective.txt").write_bytes(GOAL)
        (case/"model.py").write_text(MODEL); (case/"checker.py").write_text(CHECKER)
        config=dict(model=[sys.executable,str(case/"model.py"),variant],verifier=[sys.executable,str(case/"checker.py")],evidence_files=["checker.py"],live_research=False,memory=False,timeout=5)
        (case/"config.json").write_text(json.dumps(config,indent=2))
        argv=[sys.executable,repo/"research","--config",case/"config.json","--goal-file",case/"objective.txt","--run",case/"run","--steps","1"]
        if mode: argv.extend(["--learning",mode])
        result=call(case,*argv)
        statepath=case/"run"/"state.json"
        if not statepath.exists():
            observe(name,"interface_available",False,result["stderr"])
            continue
        state=json.loads(statepath.read_text())
        observe(name,"bounded_closed_stdin",result["exit"]==0,result["stderr"])
        observe(name,"exact_goal",state.get("objective")==GOAL.decode())
        models=lines(case/"model-calls.jsonl"); checks=lines(case/"checker-calls.jsonl")
        observe(name,"external_model_and_checker_invoked",bool(models and checks))
        observe(name,"delegated_goal_exact",all(x.get("objective")==GOAL.decode() for x in models+checks) and bool(models and checks))
        observe(name,"verification_scope",(state.get("status")=="verified")== (variant=="positive"),str(state.get("status")))
        before=len(models); resumed=call(case,sys.executable,repo/"research","--resume",case/"run")
        state=json.loads(statepath.read_text())
        observe(name,"resume_exact_and_no_model_duplicate",state.get("objective")==GOAL.decode() and len(lines(case/"model-calls.jsonl"))==before)
        call(case,sys.executable,repo/"xfactor.py","report",case/"run")
        if variant=="positive":
            call(case,sys.executable,repo/"integrations"/"passes.py","learn",case/"run","--pace","guided")
            call(case,sys.executable,repo/"integrations"/"passes.py","lesson",case/"run","--kind","recap")
            with (case/"checker.py").open("a") as f:f.write("\n# Evidence changed after verification.\n")
            report=call(case,sys.executable,repo/"xfactor.py","report",case/"run")
            observe(name,"drift_report_withdraws_verified", "stale" in report["stdout"].lower() or "drift" in report["stdout"].lower() or "changed" in report["stdout"].lower(),report["stdout"])
            call(case,sys.executable,repo/"integrations"/"passes.py","lesson",case/"run","--kind","recap")
    identity=subprocess.run(["git","-C",str(repo),"rev-parse","HEAD"],capture_output=True,text=True)
    status=subprocess.run(["git","-C",str(repo),"status","--short"],capture_output=True,text=True)
    summary=dict(label=a.label,revision=a.revision or identity.stdout.strip(),working_tree="archive" if a.revision else status.stdout,source_sha256=start_hashes,source_unchanged_during_execution=start_hashes==source_hashes(),goal_sha256=hashlib.sha256(GOAL).hexdigest(),scope="synthetic deterministic external command integration and artifact rubric; no human learning measurement",observations=observations)
    (root/"observations.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps(dict(label=a.label,commands=len(records),checks=len(observations),passed=sum(x["pass_"] for x in observations),output=str(root)),indent=2))
if __name__=="__main__":main()
