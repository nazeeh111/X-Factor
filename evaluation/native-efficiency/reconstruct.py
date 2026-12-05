"""Rebuild a frozen visible method from the public parent and compact deltas."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile

BASE = Path(__file__).resolve().parent
PARENT = "98531349530e549c04e77d671d4ff1b81bd801ea"
TREE = "6d9d5f67a346ec327a0c2aff12fb8c6ad723fa95"
PATHS = [".agents","xfactor.py","research","research_policy.py","integrations","docs","CLI.md","README.md","catalog"]
PATCHES = {"9853134":[], "0ce7e4f":["first-candidate.patch"],
           "ec1fb97":["first-candidate.patch","retry-check.patch"],
           "68ee118":["recorded.patch"],"a261b43":["recorded.patch","routing-clarification.patch"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision",choices=PATCHES)
    parser.add_argument("output",type=Path)
    parser.add_argument("--repo",type=Path,default=BASE.parents[1],help="checkout containing the public parent")
    parser.add_argument("--base",default=PARENT,help="equivalent local commit with the exact original tree")
    args = parser.parse_args()
    repo = ["git","-C",str(args.repo.resolve())]
    tree = subprocess.check_output([*repo,"rev-parse",args.base+"^{tree}"],text=True).strip()
    if tree != TREE:
        parser.error("base revision does not match the pinned public tree")
    out = args.output.resolve()
    if out.exists() and any(out.iterdir()):
        parser.error("output must be empty")
    out.mkdir(parents=True,exist_ok=True)
    archive = subprocess.check_output([*repo,"archive",args.base,*PATHS])
    subprocess.run(["tar","-xf","-","-C",str(out)],input=archive,check=True)
    subprocess.run(["git","-C",str(out),"init","-q"],check=True)
    with ZipFile(BASE/"frozen-methods.zip") as z:
        for name in PATCHES[args.revision]:
            subprocess.run(["git","-C",str(out),"apply","--whitespace=nowarn","-"],input=z.read(name),check=True)
    signature = hashlib.sha256()
    for p in sorted(out.rglob("*")):
        if p.is_file() and ".git" not in p.relative_to(out).parts:
            signature.update(p.relative_to(out).as_posix().encode()+b"\0")
            signature.update(hashlib.sha256(p.read_bytes()).digest())
    target = json.loads((BASE/"methods.json").read_text())[args.revision]
    if signature.hexdigest() != target:
        raise SystemExit("Reconstructed content differs from the pinned input")
    print(f"Verified {args.revision} at {out}")


if __name__ == "__main__":
    main()
