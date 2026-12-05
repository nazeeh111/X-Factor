#!/usr/bin/env python3
"""Real pseudo-terminal initial choice and resume preference journey."""
import argparse
import json
import os
from pathlib import Path
import pty
import select
import subprocess
import sys
import time
from replay import GOAL, MODEL, CHECKER

def terminal(argv,cwd):
    master,slave=pty.openpty(); start=time.monotonic(); output=b""; sent=False
    env=dict(os.environ);env.pop("CODEX_THREAD_ID",None)
    p=subprocess.Popen(list(map(str,argv)),cwd=cwd,env=env,stdin=slave,stdout=slave,stderr=slave,close_fds=True)
    os.close(slave)
    while time.monotonic()-start<30:
        if select.select([master],[],[],0.1)[0]:
            try: chunk=os.read(master,65536)
            except OSError:break
            if not chunk:break
            output+=chunk
            if not sent and b"Choose" in output and p.poll() is None:
                os.write(master,b"both\nautonomous\nmanual\n");sent=True
        if p.poll() is not None:break
    if p.poll() is None:p.kill()
    p.wait();os.close(master)
    return dict(argv=list(map(str,argv)),environment_override="CODEX_THREAD_ID removed to simulate standalone terminal",exit=p.returncode,stdout=output.decode(errors="replace"),choice_sent=sent,seconds=round(time.monotonic()-start,4))

def main():
    p=argparse.ArgumentParser();p.add_argument("--repo",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    repo=a.repo.resolve();root=a.output.resolve();root.mkdir(parents=True,exist_ok=False)
    (root/"objective.txt").write_bytes(GOAL);(root/"model.py").write_text(MODEL);(root/"checker.py").write_text(CHECKER)
    (root/"config.json").write_text(json.dumps(dict(model=[sys.executable,str(root/"model.py"),"positive"],verifier=[sys.executable,str(root/"checker.py")],evidence_files=["checker.py"],live_research=False,memory=False)))
    commands=[terminal([sys.executable,repo/"research","--goal-file",root/"objective.txt","--config",root/"config.json","--run",root/"run","--steps","1"],root)]
    for extra in ([],["--learning","end"],[]):
        argv=[sys.executable,str(repo/"research"),"--resume",str(root/"run"),*extra]
        r=subprocess.run(argv,cwd=root,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=30)
        commands.append(dict(argv=argv,exit=r.returncode,stdout=r.stdout,stderr=r.stderr))
    (root/"commands.json").write_text(json.dumps(commands,indent=2))
    print(json.dumps(commands,indent=2))
if __name__=="__main__":main()
