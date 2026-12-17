"""Present native packets to a model proposing the next priority expression."""
import json
from pathlib import Path
import subprocess
import sys
import time


class Ledger:
    def __init__(self,desk,task):
        self.desk=Path(desk)
        self.task=task
        self.commands=[]
        self.request=None
        self.rounds=0

    def call(self,*args,timeout):
        cmd=[sys.executable,"-B","-S",*args]
        started=time.monotonic()
        r=subprocess.run(cmd,capture_output=True,cwd=self.desk,timeout=max(.01,timeout))
        self.commands.append(dict(route=args[0],exit=r.returncode,wall_s=time.monotonic()-started))
        if r.returncode:
            raise ValueError(r.stderr.decode(errors="replace")[-400:])
        return json.loads(r.stdout)

    def begin(self,timeout):
        self.request=self.call("engine/research","--native","--goal-file","task.txt","--config","config.json",
                               "--run","run","--steps","8","--involvement","autonomous","--knowledge","isolated",
                               timeout=timeout)
        return self.prompt()

    def prompt(self):
        # Keep the actual request available in the desk. Return it to the investigator.
        return json.dumps(self.request,separators=(",",":"))

    def submit(self,expr,expected,timeout):
        # The host supplies the common transport fields. The investigator supplies the scientific proposal.
        reply=dict(request_id=self.request["request_id"],strategy="Sequential row priority",
                   certificate=expr,claim="Assess the worst surviving determinant on the registered training panels.")
        if self.rounds==0:
            reply["research_check"]=dict(local_calculation="Evaluate a rule on the supplied finite population only.")
        (self.desk/"entry.json").write_text(json.dumps(reply))
        self.request=self.call("engine/xfactor.py","submit","run","entry.json","--next",timeout=timeout)
        state=json.loads((self.desk/"run/state.json").read_bytes())
        self.rounds+=1
        record=state["history"][-1]
        if (len(state["history"])!=self.rounds or record["response"]["certificate"]!=expr
                or record["check"].get("progress_metric",{}).get("value")!=expected):
            raise ValueError("Independent training check and X Factor disagree")
        return self.prompt()
