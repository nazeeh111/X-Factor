"""Check which revision a returned statement actually cites, and time the lookup."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter, process_time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = "324d413b7392468c4bbef80068f4ec6d14ceb2fc"
METHODS = ("previous", "rebuild", "index")
SIZES = (16, 256, 1200)
ORDER = [METHODS[n:]+METHODS[:n] for n in range(3)]


def need(valid, reason):
    if not valid:
        raise ValueError(reason)


def observation(source, method, length, withdrawn=False):
    import xfactor
    from integrations import lineage
    # Reuse the recurrence fixture. Append two complete rechecks in different
    # orders, so an attempt number is not its final assessment number.
    make = runpy.run_path(str(HERE/"worker.py"), init_globals=dict(lineage=lineage))["make"]
    with TemporaryDirectory() as temp:
        work = Path(temp).resolve()
        directory = work/"research-runs"/"original"
        directory.mkdir(parents=True)
        state = make(work, length)
        state["rechecks"] = [dict(attempt=n, revision=0, check=state["history"][n-1]["check"])
                             for n in [*range(1, length+1), *range(length,0,-1)]]
        fingerprint = lineage.digest([state["history"],state["rechecks"]])
        ledger = directory/"state.json"
        text = json.dumps(state, sort_keys=True)
        ledger.write_text(text)
        if withdrawn:
            (work/"seed").write_text("4")
        query = dict(objective="Compute the residues.",config=dict(knowledge="project",knowledge_root=str(work)))
        reader = work/"research-runs"/"reader"
        start = perf_counter(), process_time()
        leads = xfactor.context(reader, query)
        elapsed, cpu = perf_counter()-start[0], process_time()-start[1]
        need(text == ledger.read_text(), "A lookup wrote the state")
        if withdrawn:
            need(not leads, "Exposed a withdrawn dependent")
        else:
            row, = leads
            need(row["attempt"] == length and row["prior_claim"] == state["history"][-1]["check"]["verified_claim"]
                 and row["evidence"]["status"] == "unresolved","Incorrect first lead")
        named = sum(r.get("recheck") == 2*length+1-r["attempt"] and
                    r.get("request_id") == "trial-"+str(r["attempt"]) for r in leads)
        return dict(length=length, withdrawn=withdrawn, history=fingerprint, named=named, leads=len(leads),
                    cpu_s=cpu, wall_s=elapsed, lead_bytes=len(json.dumps(leads).replace(str(work), "project").encode()))


def block(source, method):
    sys.path.insert(0,str(source))
    import xfactor
    if method == "rebuild":
        original = xfactor.attempt_checks
        xfactor.attempt_checks = lambda state, snapshots=None: original(state)
    rows = [observation(source, method, n) for n in SIZES]
    rows.append(observation(source, method, SIZES[-1], True))
    files = ["xfactor.py","integrations/prior_findings.py","integrations/lineage.py"]
    return dict(method=method, rows=rows, code={f:sha256((source/f).read_bytes()).hexdigest() for f in files})


def collect(output, repeats):
    with TemporaryDirectory() as temp, output.open("x") as out:
        base = Path(temp).resolve()
        files = subprocess.check_output(["git","archive",PREVIOUS,"xfactor.py","research_policy.py",
                                         "integrations","catalog"],cwd=ROOT)
        subprocess.run(["tar","-xf","-"],input=files,cwd=base,check=True)
        for i, order in enumerate(ORDER[:repeats]):
            for method in order:
                source = base if method == "previous" else ROOT
                row = json.loads(subprocess.check_output(
                    [sys.executable,"-IBS",__file__,"--worker",method,"--source",source]))
                print(json.dumps(dict(row,trial=i),sort_keys=True),file=out,flush=True)


def score(path):
    results = [json.loads(line) for line in path.read_text().splitlines()]
    need(len(results) in (3,9), "Missing trials")
    need([(r["trial"],r["method"]) for r in results] ==
         [(i,m) for i,order in enumerate(ORDER[:len(results)//3]) for m in order], "Schedule mismatch")
    fixed, code, sizes = {}, {}, {}
    for block in results:
        method = block["method"]
        need(code.setdefault(method,block["code"]) == block["code"], "Reader changed")
        need([(r["length"],r["withdrawn"]) for r in block["rows"]] ==
             [(n,False) for n in SIZES] + [(SIZES[-1],True)], "Incomplete tasks")
        for row in block["rows"]:
            n = row["length"]
            need(fixed.setdefault(n,row["history"]) == row["history"], "Different history")
            need(row["leads"] == int(not row["withdrawn"]) and
                 row["named"] == int(method != "previous" and not row["withdrawn"]), "Source locator")
            key = (n,row["withdrawn"],method=="previous")
            need(sizes.setdefault(key,row["lead_bytes"]) == row["lead_bytes"], "Return size differs")
            need(all(0 < row[k] < float("inf") for k in ("cpu_s","wall_s")), "Nonpositive interval")
    need(code["rebuild"] == code["index"] != code["previous"], "Version mismatch")
    for i in range(4):
        for method in METHODS:
            group = [r["rows"][i] for r in results if r["method"] == method]
            row = group[0]
            print(row["length"], "stale" if row["withdrawn"] else "intact", method,
                  row["named"], row["lead_bytes"],
                  *(round(median(r[k] for r in group),6) for k in ("cpu_s","wall_s")))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--worker",choices=METHODS)
    p.add_argument("--source",type=Path)
    p.add_argument("--measure",type=Path)
    p.add_argument("--rounds",type=int,choices=(1,3),default=3)
    args = p.parse_args()
    if args.worker:
        print(json.dumps(block(args.source,args.worker)))
    else:
        if args.measure:
            collect(args.measure,args.rounds)
        score(args.measure or HERE/"revised.jsonl")
