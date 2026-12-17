"""Measure the cost of recording an already available answer. No model calls."""
import argparse
import hashlib
import json
from pathlib import Path
import resource
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).resolve().parent
CASES = HERE.parent / "replication" / "cases"
ROOT = HERE.parents[1]
MODES = ("packet","record","direct")
CHECKER = """import sys,json
from pathlib import Path
from tasks import grade,packet
q = json.load(sys.stdin)
key = sys.argv[1]
valid = q["objective"] == packet(key,1) and grade(key,1,q["response"]["certificate"])["complete"]
print(json.dumps({"status":"partial" if valid else "unresolved","detail":"Numerical outcome only",
                  "verified_claim":"The submitted numbers pass "+key+"." if valid else None}))
"""


def fixture(directory, name):
    files = ["tasks.py","inputs.json","truth.json",name+".1.txt"]
    for f in files:
        shutil.copyfile(CASES/f,directory/f)
    (directory/"check.py").write_text(CHECKER)
    answer = json.loads((directory/"truth.json").read_bytes())[name][0]["answer"]
    response = dict(strategy="Replay the published fixture",claim="Test the supplied answer",
                    research_check=dict(local_calculation="This is the released numerical control."),certificate=answer)
    (directory/"answer.json").write_text(json.dumps(response))
    cfg = dict(verifier=[sys.executable,"-B","-S","check.py",name],evidence_files=files+["check.py"],
               live_research=True, memory=False, timeout=180)
    (directory/"config.json").write_text(json.dumps(cfg))
    return response, cfg


def trial(name, mode, repeat):
    with TemporaryDirectory() as folder:
        work = Path(folder)
        reply, cfg = fixture(work,name)
        common = ["--goal-file",name+".1.txt","--config","config.json","--run","r",
                  "--steps","1","--knowledge","isolated","--involvement","autonomous"]
        def run(command, payload=None):
            r = subprocess.run(command,cwd=work,input=json.dumps(payload).encode() if payload else None,
                               capture_output=True,timeout=300)
            if r.returncode:
                raise ValueError(r.stderr[-1000:])
            return json.loads(r.stdout),len(r.stdout)

        start = time.monotonic()
        usage = resource.getrusage(resource.RUSAGE_CHILDREN)
        began = time.process_time()
        prompt_bytes = 0
        if mode == "direct":
            objective = (work/(name+".1.txt")).read_text()
            result, _ = run(cfg["verifier"],dict(objective=objective,response=dict(reply,request_id="fixture")))
        else:
            prefix = [sys.executable,"-B","-S",str(ROOT/"research")]
            if mode == "packet":
                packet,prompt_bytes = run(prefix+["--native",*common])
                result,_ = run([sys.executable,"-B","-S",str(ROOT/"xfactor.py"),"submit","r","-","--next"],
                               dict(reply,request_id=packet["request_id"]))
            else:
                result,_ = run(prefix+["--record","answer.json",*common])
            result = result["latest"]
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu = time.process_time()-began + after.ru_utime+after.ru_stime-usage.ru_utime-usage.ru_stime
        elapsed = time.monotonic()-start
        if result["status"]!="partial" or result.get("verified_claim")!="The submitted numbers pass "+name+".":
            raise ValueError(f"Failed control {mode} {name}")
        ledger = work/"r/state.json"
        if mode != "direct":
            state = json.loads(ledger.read_bytes())
            if (state["steps"]!=1 or len(state["history"])!=1 or state["status"]!="exhausted"
                    or state["pending"] or state["history"][0]["response"]["certificate"]!=reply["certificate"]
                    or set(result["evidence_sha256"])!=set(cfg["evidence_files"])):
                raise ValueError("The check failed to leave an equivalent reproducible record")
        return dict(case=name,mode=mode,block=repeat,wall_s=round(elapsed,5),cpu_s=round(cpu,5),
                    packet_bytes=prompt_bytes,ledger=ledger.exists(),
                    processes=1 if mode=="direct" else 2 if mode=="record" else 3,
                    certificate_sha256=hashlib.sha256(json.dumps(reply["certificate"],sort_keys=True).encode()).hexdigest())


def design():
    for index in range(3):
        for j, case in enumerate(("R01","R02","R03")):
            shift = (index+j)%3
            for mode in MODES[shift:]+MODES[:shift]:
                yield case,mode,index+1


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    args = parser.parse_args()
    if args.output and args.output.exists():
        parser.error("Supply an unused output path")
    for plan in design():
        line=json.dumps(trial(*plan))
        print(line,flush=True)
        if args.output:
            with args.output.open("a") as f:
                print(line,file=f)
