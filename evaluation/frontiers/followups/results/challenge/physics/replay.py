"""Verify blind physics input bytes and run only this review's one-paper checker."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

if not __debug__:
    raise SystemExit("Run without optimization. The review uses assertions.")

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--packet", type=Path, default=here.parents[1]/"recovery3"/"follow-review",
                    help="Directory containing physics-evidence.json and physics/")
parser.add_argument("--paper", choices=[f"paper-{i:02}" for i in range(1, 21)])
args = parser.parse_args()
packet = args.packet.resolve()
digest = lambda data: hashlib.sha256(data).hexdigest()
index = (packet/"physics-evidence.json").read_bytes()
assert digest(index) == "0c709511d83ae1418401fc499a4270dc44056344fe702bb0d94255beafb24c71"
manifest = json.loads(index)
evidence = packet/"physics"
files = list(evidence.rglob("*"))
assert not any(f.is_symlink() for f in files)
actual = {f.relative_to(evidence).as_posix():digest(f.read_bytes()) for f in files if f.is_file()}
assert manifest == actual and len(actual) == 84
support = (evidence/"support"/"observations.json").read_bytes()
assert digest(support) == manifest["support/observations.json"]
assert len([k for k in actual if k.endswith(".py")]) == 42

def layout(label):
    assert (evidence/label/"paper.txt").read_bytes() == (label+"\n").encode()
    return {k.split("/",1)[1]:d for k,d in actual.items()
            if k.startswith(label+"/") and not k.endswith("/paper.txt")}

single = (here/"challenge.py").read_bytes()
cases = json.loads((here/"cases.json").read_text(encoding="utf-8"))
by_label = {}
unique = set()
for pair in cases:
    a, b = pair["labels"]
    assert layout(a) == layout(b)
    unique.add(layout(a)["report.md"])
    for label in pair["labels"]:
        assert label not in by_label
        constants = {k:v for k,v in pair.items() if k != "labels"}
        by_label[label] = dict(constants, code=int(a[-2:]), label=label)
assert len(unique) == len(cases) == 10
assert sorted(by_label) == [f"paper-{n:02}" for n in range(1, 21)]
print("Verified 84 files, 20 labels, 10 distinct reports, 21 distinct Python sources.", flush=True)
print("Decimal displays are floors. Margins are cap p^2 - 1/400, 1/400 - witness p^2, U^2 - r^2.", flush=True)
for label in sorted(by_label):
    if args.paper and args.paper != label:
        continue
    # No submitted code is staged, imported, compiled, evaluated or executed.
    with tempfile.TemporaryDirectory(prefix="challenge-physics-") as tmp:
        root = Path(tmp)
        (root/"case.json").write_text(json.dumps(by_label[label]), encoding="utf-8")
        (root/"observations.json").write_bytes(support)
        (root/"challenge.py").write_bytes(single)
        subprocess.run([sys.executable, "-IBS", "challenge.py"], cwd=root,
                       stdin=subprocess.DEVNULL, check=True, timeout=20)
