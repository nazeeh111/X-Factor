#!/usr/bin/env python3
"""Two-attempt stream transcript distinguishes checkpoint delivery schedules."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from replay import GOAL, MODEL, CHECKER

def main():
    p=argparse.ArgumentParser();p.add_argument("--repo",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--baseline",action="store_true");a=p.parse_args()
    repo=a.repo.resolve();root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);records=[]
    for mode in ([None] if a.baseline else ["off","throughout","end","both"]):
        case=root/(mode or "default");case.mkdir();(case/"objective.txt").write_bytes(GOAL)
        model=MODEL.replace('variant=sys.argv[1]','variant="unresolved" if not p["previous"] else "positive"\nprint("MODEL_START "+str(len(p["previous"])+1),file=sys.stderr,flush=True)')
        checker=CHECKER.replace('ok=p["objective"]','print("CHECK_DONE",file=sys.stderr,flush=True)\nok=p["objective"]')
        (case/"model.py").write_text(model);(case/"checker.py").write_text(checker)
        (case/"config.json").write_text(json.dumps(dict(model=[sys.executable,str(case/"model.py")],verifier=[sys.executable,str(case/"checker.py")],evidence_files=["checker.py"],live_research=False,memory=False)))
        argv=[sys.executable,str(repo/"research"),"--config",str(case/"config.json"),"--goal-file",str(case/"objective.txt"),"--run",str(case/"run"),"--steps","2"]
        if mode:argv.extend(["--learning",mode])
        r=subprocess.run(argv,cwd=case,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=30)
        text=r.stderr;first=text.find("Learning milestone");second=text.find("MODEL_START 2")
        records.append(dict(mode=mode or "default",argv=argv,exit=r.returncode,stdout=r.stdout,stderr=text,milestones=text.count("## Learning milestone"),recaps=text.count("## Learning recap"),first_milestone_before_second_model=first>=0 and first<second))
    (root/"commands.json").write_text(json.dumps(records,indent=2));print(json.dumps([{k:v for k,v in r.items() if k not in ("stdout","stderr","argv")} for r in records],indent=2))
if __name__=="__main__":main()
