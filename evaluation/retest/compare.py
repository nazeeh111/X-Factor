"""Counterbalanced correction replay. Timings include process launches and failed checks."""
import argparse
import hashlib
import json
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parents[1]
SOURCE = HERE.parent / "discovery-and-transfer" / "transfer"
sys.path.insert(0, str(SOURCE / "private"))
from reference import solve

GOAL = "Identify sharp response intervals and exact histogram counts for six calibrated panels, then compare panels 0 and 1 and size storage for panel 0."
MODES = ("selective", "all", "fresh")


def packets(root, fresh=False):
    proposals = []
    inputs = {}
    for key, first in enumerate([210 if fresh else 211, 210, 212, 213, 214, 215]):
        reading = json.loads((SOURCE/"packet/current.json").read_bytes())
        reading["moment1"] = first
        inputs[str(key)] = reading
        result = solve(reading)
        for kind in (("range", "count") if key < 2 else ("count",)):
            value = [result["lo"], result["hi"]] if kind == "range" else result["count"]
            proposals.append(dict(certificate=dict(evidence_group=str(key),kind=kind,value=value)))
    inputs["comparison"] = dict(ranges=[proposals[i]["certificate"]["value"] for i in (0,2)])
    inputs["storage"] = dict(n=proposals[1]["certificate"]["value"])
    intervals = inputs["comparison"]["ranges"]
    common = [max(a for a,b in intervals), min(b for a,b in intervals)]
    proposals.extend([dict(certificate=dict(evidence_group="comparison",common=common),depends_on=[1,3]),
                      dict(certificate=dict(evidence_group="storage",bytes=8*inputs["storage"]["n"]),depends_on=[2])])
    for k,v in inputs.items():
        (root/(k+".json")).write_text(json.dumps(v))
    shutil.copyfile(SOURCE/"private/independent.py",root/"independent.py")
    shutil.copyfile(HERE/"verify.py",root/"verify.py")
    cfg = dict(verifier=[sys.executable,"-B","-S","verify.py"], memory=False,
               evidence_files=["verify.py","independent.py"],
               evidence_groups={k:[k+".json"] for k in inputs})
    (root/"config.json").write_text(json.dumps(cfg))
    return proposals


def execute(root, *argv, data=None):
    result = subprocess.run([sys.executable, "-B", "-S", *map(str, argv)], input=json.dumps(data),
                            text=True, capture_output=True, cwd=root, timeout=180)
    if result.returncode:
        raise ValueError(result.stderr[-1000:])
    return json.loads(result.stdout)


def establish(root, *, fresh):
    proposals = packets(root, fresh=fresh)
    q=execute(root,ENGINE/"research","--native",GOAL,"--config","config.json","--run","r","--steps","14")
    for fields in proposals:
        response=dict(fields, request_id=q["request_id"], strategy="Match low and high moment sums.",
                      claim="Test this panel certificate.", sources=["X-HarnessBench spectroscopy, supplied data"])
        q=execute(root,ENGINE/"xfactor.py","submit","r","-","--next",data=response)
    return execute(root,ENGINE/"research","--trace","r")


def measure(action):
    start=time.perf_counter()
    before=resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu=time.process_time()
    value=action()
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    used=time.process_time()-cpu+after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime
    return value, dict(wall_s=round(time.perf_counter()-start,4),cpu_s=round(used,4))


def trial(root, mode, repetition):
    # All arms start with the same real, pre-correction scientific work. A restart gives it up.
    initial, setup = measure(lambda: establish(root, fresh=False))
    assert all(row["state"]=="current" for row in initial["findings"])
    original=(root/"r/state.json").read_bytes()
    corrected = json.loads((root/"0.json").read_bytes())
    corrected["moment1"]=210
    (root/"0.json").write_text(json.dumps(corrected))
    outputs = {}
    def repair():
        if mode=="fresh":
            # No prior ledger, answers, or merged solver results in this work directory.
            out=root/"restart"
            out.mkdir()
            return establish(out,fresh=True)
        out=root
        trace=execute(out,ENGINE/"research","--retest","r", *(["--all"] if mode=="all" else []))
        outputs["retest"]=trace["rechecked"]
        for i,k in ((2,"unresolved"),(10,"blocked")):
            assert trace["findings"][i-1]["state"] == k
        assert trace["remaining"]==4
        assert trace["rechecked"] == ([1,2,9] if mode=="selective" else list(range(1,10)))
        old = json.loads(original)
        assert json.loads((out/"r/state.json").read_bytes())["history"]==old["history"]
        count=solve(corrected)["count"]
        # Record two new scientific submissions. Keep the withdrawn pair.
        (out/"storage.json").write_text(json.dumps(dict(n=count)))
        packet=execute(out,ENGINE/"research","--resume","r")
        for c, parents in ((dict(evidence_group="0",kind="count",value=count),[]),
                           (dict(evidence_group="storage",bytes=count*8),[11])):
            reply=dict(request_id=packet["request_id"], strategy="Recompute after recalibration.",
                       claim="Updated count or storage.", certificate=c)
            if parents:reply["depends_on"]=parents
            packet=execute(out,ENGINE/"xfactor.py","submit","r","-","--next",data=reply)
        return execute(out,ENGINE/"research","--trace","r")
    final, cost=measure(repair)
    current=[node for node in final["findings"] if node["state"]=="current"]
    statements=sorted(node["statement"] for node in current)
    assert len(statements)==len(set(statements))==10, final
    assert "Panel 0 has exactly 18225 histograms." in statements
    assert "One 64-bit word per histogram requires 145800 bytes." in statements
    return dict(repetition=repetition, mode=mode, initial=setup, correction=cost,
                checks=(len(outputs["retest"])+2 if outputs else 10), proposals=2 if outputs else 10,
                withdrawn=2 if outputs else 0, confirmed=len(statements),
                conclusions=hashlib.sha256(json.dumps(statements).encode()).hexdigest())


def main():
    if not __debug__:
        raise RuntimeError("Validation requires assertions. Run without -O.")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats",type=int,default=3)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    if args.repeats<1:parser.error("Expected a positive repeat count.")
    if args.output and args.output.exists():parser.error("Use a fresh output file.")
    rows=[]
    for i in range(args.repeats):
        for mode in MODES[i%3:]+MODES[:i%3]:
            with tempfile.TemporaryDirectory(prefix="flow-") as d:
                row=trial(Path(d),mode,i+1)
            rows.append(row)
            print(json.dumps(row),flush=True)
            if args.output:
                with args.output.open("a") as f:print(json.dumps(row),file=f)
    assert len({row["conclusions"] for row in rows}) == 1


if __name__ == "__main__":
    main()
