"""Reconstruct the independent review in a temporary copy of its original layout."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
REVIEW=HERE/"review"
ORIGINAL="0eb6d5bb5dad28bd6ebf64ef65f357f00792a6c5614a00a29faf5971b5adb6c9"
REDACTED="3aefc1c0bd1c6352d6032a4eaed9a5110e46f3b67c6361a3c26372f3548f462b"


def copy(source, target, expected=None):
    raw=source.read_bytes()
    if source==REVIEW/"REVIEW.md":
        # Recover the exact original relative links and local replay command.
        raw=raw.replace(b"../cases/",b"../paper-private/cases/").replace(
            b"python3 -IBS ../vetting.py",b"python3 -IB -W error verify.py")
    if expected is not None and sha256(raw).hexdigest()!=expected:
        raise ValueError("Changed review input "+str(source))
    target.parent.mkdir(exist_ok=True,parents=True)
    with target.open("xb") as f:
        f.write(raw)


def replay(root):
    receipt=(REVIEW/"review.sha256").read_bytes()
    if sha256(receipt).hexdigest()!=ORIGINAL:
        raise ValueError("Original review manifest changed")
    base=root/".validation/paper-private/cases"
    mirror=root/".validation/paper-vetting"
    for name,expected in json.loads((HERE/"freeze.json").read_bytes())["files"].items():
        copy(HERE/"cases"/name,base/name,expected)
    for name in ("author.md","vetting.md","freeze.json"):
        copy(HERE/name,root/"evaluation/paper-transfer"/name)
    entries=[]
    for line in receipt.decode().splitlines():
        expected,name=line.split("  ")
        source=REVIEW/name
        if name.startswith("standalone/"):
            # The original evidence folders repeated identical source and data files.
            _,task,variant,leaf=name.split("/",3)
            source={"evidence/solve.py":REVIEW/("independent_"+task+".py"),
                    "input.json":base/task/(variant+".json"),
                    "question.txt":base/task/"question.txt"}[leaf]
        if name=="isolated.log":
            # Only a local project path in a failed cleanup traceback was removed.
            expected=REDACTED
        copy(source,mirror/name,expected)
        entries.append(f"{expected}  {name}\n")
    (mirror/"review.sha256").write_text("".join(entries))
    subprocess.run([sys.executable,"-IBS","-W","error","verify.py"],cwd=mirror,check=True)


if __name__=="__main__":
    with TemporaryDirectory() as directory:
        replay(Path(directory))
