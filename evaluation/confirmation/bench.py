"""Stage and observe a registered fresh question without loading the scientific keys."""
import argparse
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
if __package__:
    from ..replication import desks
else:
    sys.path.insert(0, str(HERE.parent/"replication"))
    import desks

TASKS = ("R04","R05","R06")
ARMS = ("native","frozen","candidate","auto","record","packet")
SECONDS = 600
SOLVE = """Use the supplied X Factor skill in engine/.agents/skills/x-factor/SKILL.md.
Choose your own research approach. Work directly on the problem first. Save the complete answer and
reproduction files early, then keep an isolated run for the result. The registered checker compares files.
It cannot verify your scientific conclusions. Preserve final.json and the solver even if recording fails.
Prepare a reply.json object with strategy and claim strings, the contents of final.json as certificate,
and research_check.local_calculation explaining the scope of this closed calculation."""
FLAGS = "--goal-file task.txt --config config.json --run run --steps 12 --knowledge isolated --involvement autonomous"
METHODS = {
    "record": SOLVE + """
Without a request_id, use
python3 participant.py run python3 -B -S engine/research --record reply.json """ + FLAGS,
    "packet": SOLVE + """
Use
python3 participant.py run python3 -B -S engine/research --native """ + FLAGS + """
Include the returned request_id in reply.json and submit it with
python3 participant.py run python3 -B -S engine/xfactor.py submit run reply.json --next""",
    "engine": """Read engine/.agents/skills/x-factor/SKILL.md. Keep an isolated X Factor run.
Start using
python3 participant.py run python3 -B -S engine/research --native """ + FLAGS + """
Submit the complete contents of final.json as the certificate with request_id, strategy, claim and any
required intake to
python3 participant.py run python3 -B -S engine/xfactor.py submit run - --next
The registered checker compares files. Scientific verification is separate. If time runs low, prioritize
the actual research, final.json, report.md and evidence/solve.py.""",
    "native": desks.METHODS["native"],
    "auto": desks.METHODS["auto"],
}


def digest_map(items):
    return desks.digest(json.dumps(items,sort_keys=True).encode())


def matrix():
    rng = random.Random(121201)
    rows = []
    for name in TASKS:
        order = list(ARMS)
        rng.shuffle(order)
        for repeat in (1,2):
            for arm in (order if repeat==1 else reversed(order)):
                token = desks.digest(f"v2:{name}:{repeat}:{arm}".encode())[:12]
                rows.append(dict(id=token,task=name,arm=arm,repeat=repeat,stage=1,
                                 seconds=SECONDS,previous=None))
    return rows


def prepare(desk, row, source, hashes, instructions, *, config=None):
    arm = row["arm"]
    if arm in {"frozen","candidate","record","packet"}:
        actual = desks.stage_runtime(source, desk/"engine")
        if hashes["record" if arm=="packet" else arm] != actual:
            raise ValueError("Wrong engine revision")
        cfg = config or dict(verifier=["python3","-B","-S","public.py","--record"],
                             evidence_files=["public.py","task.txt"],memory=False,live_research=True)
        (desk/"config.json").write_text(json.dumps(cfg))
        return instructions.get(arm, instructions["engine"])
    if arm=="auto":
        for item in json.loads((desks.ARCHIVE/"baseline.json").read_bytes())["files"]:
            name = item["path"].removeprefix(".agents/skills/autoresearch/")
            data = (source/name).read_bytes()
            if desks.digest(data)!=item["sha256"]:
                raise ValueError("Unexpected AutoResearch method")
            dest = desk/"method"/name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
    return instructions[arm]


def publish(desk, row, instructions, *, private, ignored=""):
    (desk/"METHOD.md").write_text(instructions+"\n")
    (desk/".gitignore").write_text(
        "*.pyc\n__pycache__/\nclock.json\nevents.jsonl\nDONE\nworker.lock\nSTART\n.delivery/\nautoresearch/\n"+ignored)
    initial = desks.inventory(desk)
    if any(p.is_symlink() for p in desk.rglob("*")):
        raise ValueError("Unexpected symlink")
    for name in initial:
        if (Path(name).name.lower() in {"tasks.py","truth.json","reference.py","independent.py","freeze.json",
                                        "rubric.md","rubric.json","solution.json","answers.json"}
                or name.startswith(("evaluation/","engine/evaluation/"))):
            raise ValueError("Evaluator on desk")
        data = (desk/name).read_bytes()
        if any(str(p.resolve()).encode() in data for p in private):
            raise ValueError(f"Unexpected private path in {name}")
    subprocess.run(["git","init","-q","-b","codex/trial"],cwd=desk,check=True)
    if row["arm"]=="auto":
        for cmd in (["add","."],["-c","user.name=Trial","-c","user.email=local@invalid",
                                  "commit","-q","-m","Public inputs"]):
            subprocess.run(["git",*cmd],cwd=desk,check=True)
    if desks.inventory(desk)!=initial:
        raise ValueError("Publication changed files")
    return initial


def create(store, row):
    desk = store/"desks"/row["id"]
    if (store/"receipts"/row["id"]).exists():
        raise ValueError("Receipt already exists")
    desk.mkdir(mode=0o700, parents=True, exist_ok=False)
    (desk/"evidence").mkdir()
    return desk


def stage(store, row, inputs, source, pins):
    desk = create(store,row)
    filename = row["task"]+".txt"
    raw = (inputs/filename).read_bytes()
    freeze = (HERE/"freeze.json").read_bytes()
    if (desks.digest(freeze) != pins["commitment"]
            or desks.digest(raw) != json.loads(freeze)["artifacts_sha256"][filename]):
        raise ValueError("Changed participant input")
    (desk/"task.txt").write_bytes(raw)
    for name in ("participant.py","public.py"):
        shutil.copy2(desks.HERE/name, desk/name)
    method = prepare(desk, row, source, pins["engines"], METHODS)
    rules = desks.RULES.split("If prior/")[0].rstrip()
    initial = publish(desk,row,rules+"\n\n"+method,private=[store,inputs])
    return desk, initial, {}


def verify():
    pins = json.loads((HERE/"pins.json").read_bytes())
    if digest_map(matrix()) != pins["schedule"]:
        raise ValueError("Changed schedule")
    for name, sha in pins["instrumentation"].items():
        if desks.digest((HERE.parent/name).read_bytes())!=sha:
            raise ValueError(f"Changed instrument {name}")
    return pins


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id",nargs="?")
    parser.add_argument("--store",type=Path)
    parser.add_argument("--inputs",type=Path)
    parser.add_argument("--source",type=Path)
    parser.add_argument("--recover",action="store_true")
    args = parser.parse_args()
    if not args.id:
        print(json.dumps(matrix(),indent=2))
        return
    pins = verify()
    row = next((r for r in matrix() if r["id"]==args.id),None)
    if not row or not args.store:
        parser.error("Choose a scheduled ID and private store")
    store = args.store.resolve()
    if args.recover:
        desks.recover(store,row)
        return
    if not args.inputs or (row["arm"]!="native" and not args.source):
        parser.error("Supply the input directory and method source")
    begin = time.monotonic()
    data = stage(store,row,args.inputs,args.source,pins)
    elapsed = time.monotonic()-begin
    print("Prepared",row["id"],flush=True)
    desks.monitor(store,row,*data,setup_s=elapsed)


if __name__=="__main__":
    main()
