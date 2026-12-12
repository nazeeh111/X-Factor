"""Recreate blind inputs from the public archive and replay the reviewed checks."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
RESULTS = HERE/"results"
EXPECTED = {
    "C1": "8ab88c2e1776327d0ca20c6b139f2120ad550158ec7082e9bc31c1ffe5240e80",
    "P1": "2f42728514bd29894aa6222d20ba781d334074dd4a6150cf75f2bf4a5a550bbe",
    "E1": "1fff6e54abd25fec66eea3e2f27067c67dfe8c749e36466805bfdfcdc629bd47",
}
AUDITS = {
    "C1": ["check.py","replay.py"],
    "P1": ["arithmetic.py","direct.py","replay.py","start.py","second/check.py"],
    "E1": ["verify.py"],
}


def evidence(task):
    support = json.loads((HERE/"pins.json").read_bytes())["inputs"][task]
    for name, sha in support.items():
        raw = (HERE.parents[1]/name).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=sha:
            raise ValueError(f"Changed starting evidence {name}")
        yield "support/"+name, raw
    for i in range(1, 21 if task=="C1" else 17):
        label = f"paper-{i:02d}"
        yield label+"/paper.txt", (label+"\n").encode()
        folder = RESULTS/task/label
        for file in sorted(folder.rglob("*")):
            if file.is_symlink():
                raise ValueError("Linked artifact")
            if file.is_file() and "__pycache__" not in file.parts:
                yield label+"/"+file.relative_to(folder).as_posix(), file.read_bytes()


def materialize(task, root=None):
    """Reproduce the exact label and file digest list supplied to the specialist."""
    files = dict(evidence(task))
    names = sorted(files, key=Path)
    data = {name: hashlib.sha256(files[name]).hexdigest() for name in names}
    manifest = (json.dumps(data, indent=2)+"\n").encode()
    if hashlib.sha256(manifest).hexdigest()!=EXPECTED[task]:
        raise ValueError("Review inputs changed for "+task)
    if root is None:
        return data
    base = root/"long-review"/task
    base.mkdir(parents=True)
    base.with_name(task+"-evidence.json").write_bytes(manifest)
    for name in names:
        copy = base/name
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_bytes(files[name])
    review = root/("long-grade-"+task)
    for name in AUDITS[task]:
        out = review/name
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(RESULTS/task/name, out)
    return review


def run(task, baseline=False):
    with TemporaryDirectory(prefix="x-factor-review-") as name:
        work = materialize(task, Path(name))
        def check(*argv):
            cmd = [sys.executable,"-B","-S",*argv]
            result = subprocess.run(cmd, cwd=work, check=True, text=True, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT)
            print(result.stdout, end="", flush=True)
            return result.stdout
        if task=="E1":
            flags = ["--baseline"] if baseline else []
            out = check("verify.py", *flags)
            if "Completed all paper checks" not in out or out.count("Rejected all three mutations")!=8:
                raise ArithmeticError("Incomplete engineering audit")
        if task=="C1":
            check("check.py")
            check("replay.py")
        if task=="P1":
            check("arithmetic.py")
            check("direct.py")
            check("second/check.py")
            # Four complete submitted covers, two extra analytic checks,
            # and the post-window completion. Never run all submissions.
            for group in (("01","04","10","13"), ("12",), ("15",)):
                out = check("start.py", *group)
                exits = re.findall(r"  exit (-?\d+) after ", out)
                if "TIMEOUT" in out or not exits or set(exits)!={"0"}:
                    raise ArithmeticError(f"Unsuccessful cover or supporting check {group}")
            # 08's bounded search is not a completed full-domain claim.
            out = check("start.py","08")
            if "TIMEOUT" in out or not re.search(r"evidence/scalars.py  exit 0 after",out):
                raise ArithmeticError("Missing analytic check for paper 08")


if __name__=="__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("task", choices=sorted(AUDITS))
    p.add_argument("--baseline", action="store_true", help="Also replay the 265 supplied Ta32 roots.")
    args = p.parse_args()
    run(args.task, args.baseline)
