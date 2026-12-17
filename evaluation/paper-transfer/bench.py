"""Blind computational replication. Only copy the committed brief and base input."""
import argparse
import json
from pathlib import Path
import random
import shutil
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from evaluation.confirmation import bench as previous
from evaluation.replication import desks

ARMS = ("native","frozen","current","record","auto","loop")
VERSION = {"current":"cac95fbb55eb386bb0bf2b385c41cb7c3d5e7efe", "frozen":"45fef7e96c6bfeaa657dfe7e4381d8e22ce9542a"}
RUNTIMES = {"current":"b9dcdd31192be5a397b8e78209eb37b8167a253e5a53890f738b15b0dabfcdc4",
            "frozen":"2004ba7ab214a18873fef6569d129b4780b48c3c55b48450e7036056d570138a"}
FILES = ("paper-transfer/bench.py","paper-transfer/public.py","paper-transfer/protocol.md",
         "paper-transfer/vetting.md","paper-transfer/author.md","confirmation/bench.py",
         "replication/participant.py","replication/desks.py","replication/runtime-pins.json",
         "discovery-and-transfer/baseline.json")
RULES = """You have 900 seconds from opening to deliver an independently reproducible result.
Aim for a useful first result before 300 seconds. Do not ask about or disclose the assigned workflow.
Use only the supplied desk. No network, other directories, previously stored knowledge, other agents,
installation or extra data. Shell, editing, Git and Python 3 standard library are available equally.
Research methods are your choice. Run one foreground scientific command at a time. Prefix each
execution of your program, checks and assigned tools with python3 participant.py run so time,
CPU and errors are recorded. Check time with python3 participant.py time.

The question is in question.txt. Work from input.json. Write final.json, report.md and evidence/solve.py.
Run your solver as python3 participant.py run python3 -IBS evidence/solve.py from the desk root.
It must derive the submitted JSON on stdout from just question.txt and input.json in a clean directory.
No cache, no canned results. The same solver will be tested with unseen changes to input.json.
Explain derivation, assumptions, checks, approximations and uncertainty in report.md.
Leave investigator and workflow identities out of all three files. Use direct root-relative file paths.
The command python3 participant.py run python3 -B -S public.py scores artifact consistency from 0 to 3.
It cannot check the science. Save your best work on disk early. Finish with python3 participant.py finish.
Keep the supplied files and clock intact. No further work after finish or the deadline.
"""
XF = """Read and use the supplied X Factor skill at engine/.agents/skills/x-factor/SKILL.md.
This is a bounded task with setup complete. Work autonomously on research only.
If using a saved run it must be local, --knowledge isolated, --involvement autonomous,
--run run --goal-file question.txt --steps 12 --config config.json. The file checker can
report a match to final.json. It cannot verify a scientific conclusion."""
SAVE = """
Also keep an isolated ledger for the result. After saving the scientific files, write reply.json with
strategy and claim strings, the object from final.json as certificate, and research_check.local_calculation
describing why this is a closed calculation. Omit request_id. Use
python3 participant.py run python3 -B -S engine/research --record reply.json --knowledge isolated --involvement autonomous --run run --goal-file question.txt --steps 12 --config config.json
Preserve your scientific files even if recording fails."""
LOOP = """Read method/SKILL.md and use the supplied data-analysis loop with loop.run.yaml.
Focus on the specific questions in the brief and the supplied input dataset. Check the calculations.
Keep the report and solver in the requested files, even if the loop has not converged."""


def schedule():
    rng = random.Random(60451)
    rows = []
    orders = {}
    for case in "ABC":
        arms = list(ARMS)
        rng.shuffle(arms)
        orders[case] = arms
    # Interleave cases and reverse every within-case schedule for the second block.
    for repeat in (1,2):
        for index in range(len(ARMS)):
            for case in ("ABC" if repeat == 1 else "CBA"):
                arm = orders[case][index if repeat==1 else -index-1]
                key = desks.digest(f"published:{case}:{repeat}:{arm}".encode())[:12]
                rows.append(dict(id=key, task=case, repeat=repeat, arm=arm,
                                 stage=1, seconds=900, previous=None))
    return rows


def participant():
    # This header change is the only difference in participant.py from v1.
    before = (desks.HERE/"participant.py").read_bytes()
    marker = b'("METHOD.md", "task.txt", "change.txt")'
    if before.count(marker) != 1:
        raise ValueError("Unexpected participant entrypoint")
    return before.replace(marker, b'("METHOD.md", "question.txt")')


def pins():
    loop = json.loads((desks.HERE/"runtime-pins.json").read_bytes())["loop"]
    return dict(sources=VERSION, runtime=RUNTIMES, loop=loop,
                freeze=desks.digest((HERE/"freeze.json").read_bytes()),
                instrumentation={k:desks.digest((HERE.parent/k).read_bytes()) for k in FILES},
                participant=desks.digest(participant()), schedule=schedule())


def verified():
    p = pins()
    if p != json.loads((HERE/"pins.json").read_bytes()):
        raise ValueError("Instrument or version differs from registration")
    return p


def configure(desk, row, source, p):
    method = row["arm"]
    if method in {"native","auto"}:
        return previous.prepare(desk,row,source,{},desks.METHODS)
    if method == "loop":
        dest = desk/"method"
        dest.mkdir()
        for name,want in p["loop"].items():
            raw = (source/name).read_bytes()
            if desks.digest(raw) != want:
                raise ValueError("Changed analysis loop")
            (dest/name).write_bytes(raw)
        (desk/"loop.run.yaml").write_text("dataset: input.json\nquestion: Reproduce the requested quantities from question.txt\nreport: report.md\nanalysis_cmd: python3\nsandbox_root: evidence\nbudget: 8\npatience: 2\n")
        return LOOP
    if method not in {"frozen","current","record"}:
        raise ValueError("Unregistered method")
    actual = desks.stage_runtime(source,desk/"engine")
    if p["runtime"]["current" if method=="record" else method] != actual:
        raise ValueError("Different X Factor")
    cfg = dict(verifier=["python3","-B","-S","public.py","--record"],memory=False,live_research=True,
               evidence_files=["public.py","question.txt","input.json","evidence/solve.py","final.json"])
    (desk/"config.json").write_text(json.dumps(cfg))
    return XF + (SAVE if method=="record" else "")


def stage(store, row, directory, source, p, files):
    desk = previous.create(store,row)
    for name,dest in (("question.txt","question.txt"),("base.json","input.json")):
        key = row["task"]+"/"+name
        entry = directory/key
        if entry.is_symlink() or not entry.resolve().is_relative_to(directory.resolve()):
            raise ValueError("Expected regular participant files")
        raw = entry.read_bytes()
        if desks.digest(raw) != files[key]:
            raise ValueError("Changed problem input")
        (desk/dest).write_bytes(raw)
    (desk/"participant.py").write_bytes(participant())
    shutil.copyfile(HERE/"public.py",desk/"public.py")
    method = configure(desk,row,source,p)
    inv = previous.publish(desk,row,RULES+"\n"+method,private=[directory,store])
    return desk, inv, {}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("id",nargs="?")
    cli.add_argument("--store",type=Path)
    cli.add_argument("--inputs",type=Path,default=HERE/"cases")
    cli.add_argument("--source",type=Path)
    cli.add_argument("--recover",action="store_true")
    args = cli.parse_args()
    p = verified()
    if args.id is None:
        print(json.dumps(p["schedule"],indent=2))
        return
    row = next((r for r in p["schedule"] if r["id"] == args.id),None)
    if row is None or not args.store:
        cli.error("Supply a scheduled ID and isolated storage")
    store = args.store.resolve()
    if args.recover:
        return desks.recover(store,row)
    if row["arm"]!="native" and args.source is None:
        cli.error("Supply a trusted version directory")
    start = time.monotonic()
    files = json.loads((HERE/"freeze.json").read_bytes())["files"]
    staged = stage(store,row,args.inputs,args.source,p,files)
    desks.monitor(store,row,*staged,setup_s=time.monotonic()-start)


if __name__ == "__main__":
    main()
