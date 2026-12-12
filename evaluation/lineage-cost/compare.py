"""Compare dependency walks on identical inputs before and after the history fix."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = "cac95fbb55eb386bb0bf2b385c41cb7c3d5e7efe"
SCHEDULE = (("base","new"),("new","base"),("new","base"),("base","new"))
WORK = [(1200,"chain","last"),(256,"chain","trace"),(256,"chain","withdraw"),
        (96,"chain","retest"),(96,"tree","retest")]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def block(root, label, index):
    files = {n:sha256((root/n).read_bytes()).hexdigest()
             for n in ("xfactor.py","integrations/attribution.py","integrations/lineage.py")}
    data = subprocess.check_output([sys.executable,"-IBS",HERE/"worker.py",root])
    rows = [json.loads(line) for line in data.splitlines()]
    return dict(round=index, method=label, files=files, rows=rows)


def run(rounds):
    with TemporaryDirectory() as tmp:
        base=Path(tmp).resolve()
        data=subprocess.check_output(["git","archive",BASE,"xfactor.py","research_policy.py",
                                      "integrations","catalog"],cwd=ROOT)
        subprocess.run(["tar","-xf","-"],input=data,cwd=base,check=True)
        for i,pair in enumerate(SCHEDULE[:rounds]):
            for label in pair:
                yield block(base if label=="base" else ROOT,label,i+1)


def score(records):
    require(len(records) in (2,8),"Incomplete observations")
    expected=[(i+1,label) for i,pair in enumerate(SCHEDULE[:len(records)//2]) for label in pair]
    require([(r["round"],r["method"]) for r in records]==expected,"Wrong timing order")
    codes, ledgers = {}, {}
    for obs in records:
        arm=obs["method"]
        require(codes.setdefault(arm,obs["files"])==obs["files"],"Code changed")
        require([(v["nodes"],v["shape"],v["operation"]) for v in obs["rows"]]==WORK,"Inputs")
        for i,row in enumerate(obs["rows"]):
            require(ledgers.setdefault(i,row["ledger"])==row["ledger"],"Ledger mismatch")
            require(row["wall_s"]>=0 and row["cpu_s"]>=0,"Negative cost")
            if arm=="base" and i==0:
                require(not row["ok"] and "recursion" in row["detail"].lower(),"Control did not fail")
            else:
                require(row["ok"], "Incorrect evidence state")
                if arm=="new":
                    require(row["file_reads"]<=(6 if row["operation"]=="retest" else 3),"Repeated read")
    print("workload arm median CPU-s wall-s reads, successes, N")
    for i,name in enumerate(WORK):
        for label in ("base","new"):
            rows=[r["rows"][i] for r in records if r["method"]==label]
            print(*name,label,*(round(median(r[k] for r in rows),5) for k in
                               ("cpu_s","wall_s","file_reads")),sum(r["ok"] for r in rows),len(rows))
        pairs=[{r["method"]:r["rows"][i] for r in records[j:j+2]} for j in range(0,len(records),2)]
        print("lower cost CPU, elapsed", *(sum(p["new"][k] < p["base"][k] for p in pairs)
                                           for k in ("cpu_s","wall_s")))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--measure",type=Path)
    cli.add_argument("--rounds",type=int,choices=(1,4),default=4)
    args=cli.parse_args()
    if args.measure:
        with args.measure.open("x") as target:
            for observation in run(args.rounds):
                print(json.dumps(observation,sort_keys=True),file=target,flush=True)
    path=args.measure or HERE/"observations.jsonl"
    score([json.loads(s) for s in path.read_text().splitlines()])
