"""Rebuild the anonymous method packets and run the reviewers' own calculations.

Submissions only supply data to these checks. No investigator code is run.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parent
METHODS=ROOT/"methods"
FROZEN="85c6606b43afbe88850f3f697adee4cccdc39cb137d8471faa7daea15f317682"
CHECKS={"A":["residue_check.py","crosschecks.py"],"B":["check.py"],"C":["review_beam.py"]}


def require(test,reason):
    if not test:
        raise ValueError(reason)


def hash_bytes(data):
    return sha256(data).hexdigest()


def checked(path,expected):
    raw=path.read_bytes()
    require(hash_bytes(raw)==expected,"Mismatch in "+path.name)
    return raw


def packets(root,compute):
    frozen=json.loads(checked(METHODS/"freeze-methods.json",FROZEN))
    release=json.loads(checked(ROOT/"release.json",
        "ad451269b2553095f85f89af7607852ccd241459e5b41537a693a43b8b78fc4b"))
    reviews=json.loads(checked(ROOT/"decisions.json",release["decisions.json"]))
    records=json.loads(checked(ROOT/"observations.json",release["observations.json"]))["trials"]
    guide=(ROOT/"review.md").read_text()
    checked(ROOT/"observations.zip",release["observations.zip"])
    with ZipFile(ROOT/"observations.zip") as source:
        for group,count in zip("ABC",(15,15,14),strict=True):
            rows={r["reader"]:r for r in records if r["plan"]["task"]==group}
            names=[f"record{i:02d}" for i in range(1,count+1)]
            require(set(rows)==set(names),"Wrong anonymous review group")
            local=Path(".validation/paper-readers")/group
            inputs={"guide.md":guide.replace("all 12 anonymous",f"all {count} anonymous").encode(),
                    "input.json":(ROOT/"cases"/group/"base.json").read_bytes(),
                    "question.txt":(ROOT/"cases"/group/"question.txt").read_bytes()}
            assessment={}
            for name in names:
                r=rows[name]
                key=r["cohort"]+"-"+r["plan"]["id"]
                decision=reviews.pop(group+"/"+name)
                assessment[name]={k:v for k,v in decision.items() if k!="reviewed_sha256"}
                for rel in ("evidence/solve.py","report.md","final.json"):
                    if rel not in r["artifacts"]:
                        continue
                    content=source.read(key+"/"+rel)
                    require(hash_bytes(content)==r["artifacts"][rel],"Changed evidence")
                    inputs[name+"/"+Path(rel).name]=content
            entries=[]
            for path,content in sorted(inputs.items()):
                role="artifact" if "/" in path else "requirements" if path=="guide.md" else "evidence"
                entries.append(dict(path=str(local/path),roles=[role],sha256=hash_bytes(content)))
                # Only materialize public inputs and submitted JSON for the independent checks.
                if path=="input.json" or path.endswith("/final.json"):
                    output=root/local/path
                    output.parent.mkdir(parents=True,exist_ok=True)
                    output.write_bytes(content)
            manifest=dict(files=entries,format="stackplus-review-v1",parent=None)
            packet=hash_bytes(json.dumps(manifest,sort_keys=True,separators=(",",":")).encode())
            require(packet==frozen[group]["packet"],"Changed reading packet")
            raw=(json.dumps(assessment,indent=2,ensure_ascii=False)+"\n").encode()
            require(hash_bytes(raw)==frozen[group]["decisions"],"Changed review")
            checked(METHODS/(group+"-notes.md"),frozen[group]["notes"])
            print(group,packet,len(entries),"files and",len(names),"reviews",flush=True)
            if compute:
                work=(root/local).with_name(group+"-work")
                work.mkdir()
                for filename in CHECKS[group]:
                    program=work/filename
                    program.write_bytes((METHODS/work.name/filename).read_bytes())
                    subprocess.run([sys.executable,"-IBS",program],cwd=root,check=True)
    require(not reviews and len(records)==44,"Unassigned record")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--compute",action="store_true",help="Repeat the reviewers' own numerical checks")
    args=cli.parse_args()
    with TemporaryDirectory() as tmp:
        packets(Path(tmp),args.compute)
