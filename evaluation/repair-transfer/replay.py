"""Replay unchanged correction tests on new observations. Only --measure executes case programs."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUNTIME = HERE/"runtime.sha256"
SETS = {"cases":["brief.md","inputs.json","compute.py","answers.json","review.md"],
        "replication":["independent.py","results.json","review.md"]}
LOGS = ("controls.jsonl","outages.jsonl","trials.jsonl","wire.jsonl")


def need(test, label):
    if not test:
        raise ValueError(label)


def body(path):
    need(path.is_file() and not path.is_symlink(),str(path))
    return path.read_bytes()


def digest(data):
    return sha256(data).hexdigest()


def stage(root, source=HERE):
    fixed = {}
    def put(name,data):
        file = root/name
        file.parent.mkdir(parents=True,exist_ok=True)
        with file.open("xb") as f:
            f.write(data)
        fixed[name] = digest(data)

    for line in body(RUNTIME).decode().splitlines():
        key,name = line.split("  ")
        need(not Path(name).is_absolute() and ".." not in Path(name).parts,name)
        raw = body(ROOT/name)
        need(digest(raw)==key, "Use the frozen evaluation revision for "+name)
        put(name,raw)
    for part,files in SETS.items():
        expected = "author.sha256" if part=="cases" else "reader.sha256"
        data = body(source/expected)
        seal = body(source/part/"SHA256SUMS")
        need(data==f"{digest(seal)}  {part}/SHA256SUMS\n".encode(), "Wrong "+part)
        records = []
        for name in files:
            raw = body(source/part/name)
            put(f"evaluation/repair/{part}/{name}",raw)
            records.append(f"{digest(raw)}  {name}\n")
        need("".join(sorted(records,key=lambda s:s.split("  ")[1])).encode()==seal,"Manifest mismatch")
        put(f"evaluation/repair/{part}/SHA256SUMS",seal)
        put("evaluation/repair/"+expected,data)
    pins = "".join(f"{h}  {name}\n" for name,h in sorted(fixed.items()))
    g,w = (root/"evaluation"/part for part in ("granularity","on-demand"))
    for dest in (g,w):
        (dest/"runtime.sha256").write_text(pins)
    return g,w


def run(script,*args,log=None):
    subprocess.run([sys.executable,"-IBS",script,*args],cwd=script.parent,stdin=subprocess.DEVNULL,
                   stdout=log,check=True)


def measure(g,w,out):
    # Demand every registered case property and exact agreement before timing.
    shapetest = """import sys
sys.path.insert(0,'.')
import measure as m
bank,answers,_=m.inputs(m.HERE/'cases',m.HERE/'replication')
for field in m.FIELDS:
    metrics=m.characterize(bank[field],answers[field])
    m.require(metrics['nodes']==20 and metrics['joint'],'Unexpected size or no joint decision')
    print(field,metrics)
"""
    subprocess.run([sys.executable,"-IBS","-c",shapetest],cwd=g.parent/"repair",check=True)
    for name,options in (("controls.jsonl",[]), ("outages.jsonl",["--outages"])):
        with (out/name).open("xb") as f:
            run(g/"guards.py",*options,log=f)
    run(g/"driver.py",out/"trials.jsonl")
    run(w/"wire.py",out/"wire.jsonl")


def score(g,w,source):
    for name in LOGS:
        dst = w if name=="wire.jsonl" else g
        shutil.copyfile(source/name,dst/name)
    run(g/"report.py")
    run(w/"traffic.py")


def main():
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--measure",type=Path,metavar="NEW_DIR")
    args=cli.parse_args()
    with TemporaryDirectory() as tmp:
        g,w=stage(Path(tmp).resolve())
        if args.measure:
            location=args.measure.resolve()
            location.mkdir()
            measure(g,w,location)
        else:
            location=HERE/"measurements"
            actual = "".join(f"{digest(body(location/name))}  {name}\n" for name in LOGS)
            need(body(location/"SHA256SUMS")==actual.encode(),"Changed measurements")
        score(g,w,location)


if __name__=="__main__":
    main()
