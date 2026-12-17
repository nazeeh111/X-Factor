"""Use invented inputs to test staging, the public file check, handoff and leakage barriers."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import bench
from bench import desks
import public


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def fake(inputs):
    mapping = {}
    data = {"question.txt":"Evaluate the sum of the supplied quantities.",
            "base.json":'{"values":[1.5,2.75]}', "correction.json":'{"secret":"reserved"}',
            "stress.json":'{"secret":"reserved"}',"truth.json":'{"secret":"reserved"}'}
    for name,text in data.items():
        filename = inputs/"T"/name
        filename.parent.mkdir(exist_ok=True,parents=True)
        filename.write_text(text)
        mapping["T/"+name] = desks.digest(text.encode())
    return mapping


def stage_test(store, arm, source, files, index):
    row = dict(id=f"fake{index}",arm=arm,task="T",stage=1,repeat=0,seconds=600,previous=None)
    desk, opening, copied = bench.stage(store,row,store/"library",source,bench.verified(),files)
    if any(name in opening for name in ("truth.json","correction.json","stress.json")):
        raise ValueError("An alternate input leaked")
    require(not any(b'"secret":"reserved"' in (desk/n).read_bytes() for n in opening), "Key leak")
    require(opening["input.json"]==files["T/base.json"], "Different starting conditions")
    require(not copied, "No handoff")

    def ask(*args):
        return subprocess.check_output([sys.executable,"-B","-S","participant.py",*args],
                                       cwd=desk,timeout=250).decode()

    def run(*args):
        return ask("run",sys.executable,"-B","-S",*args)

    with ThreadPoolExecutor(max_workers=1) as observers:
        controller=observers.submit(desks.monitor,store,row,desk,opening,copied,wait=120)
        try:
            intro = ask("start")
            require("Evaluate the sum" in intro and "900 seconds" in intro,"Changed introduction")
            require(run("public.py").strip()=="0","Missing file")
            (desk/"evidence/solve.py").write_text(
                'import json\nfrom pathlib import Path\n'
                'print(json.dumps({"sum":sum(json.loads(Path("input.json").read_bytes())["values"])}))\n')
            (desk/"final.json").write_text('{"sum":1}')
            require(run("public.py").strip()=="1","Wrong submission")
            (desk/"final.json").write_text(run("evidence/solve.py"))
            require(run("public.py").strip()=="2","Missing report")
            (desk/"report.md").write_text("Add both rational measurements.")
            require(run("public.py").strip()=="3","Missing reproducibility")
            if arm == "record":
                reply = dict(strategy="Add values.",claim="Proposed sum.",certificate={"sum":4.25},
                             research_check={"local_calculation":"Closed arithmetic from these two inputs."})
                (desk/"reply.json").write_text(json.dumps(reply))
                run("engine/research","--record","reply.json","--knowledge","isolated","--involvement","autonomous",
                    "--run","run","--goal-file","question.txt","--steps","12","--config","config.json")
                s=json.loads((desk/"run/state.json").read_bytes())
                require(s["config"]["memory"] is False and s["config"]["knowledge"]=="isolated",
                        "Not isolated")
                require(s["history"][0]["check"]["status"]=="unresolved", "Self-certification")
                require("Matches the submitted" in s["history"][0]["check"]["detail"], "File mismatch")
        finally:
            if not (desk/"final.json").exists():
                (desk/"final.json").write_text("{}")
            ask("finish")
        receipt=controller.result(timeout=100)
    require(not receipt["invalid"] and not receipt["changed"] and receipt["stopped_by"]=="participant",
            "Invalid test enclosure")
    require(receipt["artifacts"]["final.json"]==desks.digest((desk/"final.json").read_bytes()), "Wrong answer")


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--methods", type=Path, help="Pinned auto and loop in their own directories")
    cli.add_argument("--engines", type=Path, help="Pinned current and frozen in their own directories")
    args=cli.parse_args()
    p=bench.verified()
    require(len(p["schedule"])==len({r["id"] for r in p["schedule"]})==36, "Missing or duplicate desk")
    for letter in "ABC":
        arms=[r["arm"] for r in p["schedule"] if r["task"]==letter]
        require(set(arms)==set(bench.ARMS) and arms==arms[::-1], "Not counterbalanced")
    for invalid in (b"",b"[]",b"{}",b'{"v":NaN}',b'{"a":1,"a":1}',b'{"a":1e999}',b"\xff",b'{"a":1}'+32768*b" "):
        try:
            public.read(invalid)
        except (ValueError,RecursionError):
            continue
        raise ValueError("Invalid answer accepted by public check")
    with TemporaryDirectory() as tmp:
        store=Path(tmp).resolve()
        files=fake(store/"library")
        for i,arm in enumerate(bench.ARMS):
            key="current" if arm=="record" else arm
            directory=args.engines if key in bench.RUNTIMES else args.methods
            if arm!="native" and not directory:
                continue
            stage_test(store,arm,(directory/key).resolve() if directory else None,files,i)
        fake_row=dict(p["schedule"][0],task="T",arm="native",id="fake0")
        for extra in ("fake0","new"):
            try:
                bench.stage(store,dict(fake_row,id=extra),store/"library",None,p,dict(files,**{"T/base.json":"0"*64}))
            except (FileExistsError, ValueError):
                continue
            raise ValueError("Reopened completed desk or accepted an incorrect input commitment")
    print("All requested controls passed")


if __name__=="__main__":
    main()
