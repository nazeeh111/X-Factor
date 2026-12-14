"""Check the two retained follow-up measurements independently of the live OS."""
from collections import Counter
import gzip
from io import BytesIO
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from compare_platform import check,inventory
from replay import audit,digest,require
import rerun

PIN={
    "arm64":"0d41e88329fb28b7916833e682389d2ae4d90e051dc53fbc6e05673375583c48",
    "ubuntu":"fe7464acb521d1b102457e0c1253da348ce48fd00ded3f90b64724379bf1e5b8",
}


def replay(label,rows):
    payload=(HERE/"platforms"/(label+".jsonl.gz")).read_bytes()
    with gzip.open(BytesIO(payload)) as reader:
        raw=reader.read(2_000_000)
    require(digest(raw)==PIN[label],"Altered platform log "+label)
    records=inventory(raw.splitlines())
    with tempfile.TemporaryDirectory() as directory:
        path=Path(directory)/"observed.jsonl"
        path.write_bytes(raw)
        delta=check(path)
    expected=json.loads((HERE/"ubuntu-24.04.json").read_bytes()) if label=="ubuntu" else []
    require(rerun.identical(delta,expected),"Different comparison")
    changed={uid for uid,variant,_ in delta if variant=="base"}
    require(all({variant for uid,variant,_ in delta if uid==name}=={"base","correction","stress"}
                for name in changed) and len(delta)==3*len(changed),"Coverage of differences")
    require(all(rerun.eligible(r) and r["stderr_bytes"]==0 and r["stderr_sha256"]==digest(b"")
                for r in records.values()),"Ineligible or unaccounted execution")
    successful=Counter(r["method"] if r["cohort"]=="resumed" else "prior" for r in rows
                       if r["transferable"] and r["uid"] not in changed)
    print(label,len(records)-len(delta),"unchanged objects.",dict(sorted(successful.items())))
    for field in ("cpu_s","wall_s"):
        print(field,round(sum(v[field] for v in records.values()),2))
    return successful


if __name__=="__main__":
    rows=audit(SimpleNamespace(measure=None,solvers=False))
    methods={r["method"] for r in rows}
    for label,full,early in [("arm64",6,6),("ubuntu",4,4)]:
        require(replay(label,rows)==dict({m:full for m in methods},prior=early),"Transfer count changed")
