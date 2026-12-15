"""Rebuild the blinded reviewer's controls in an isolated scratch directory."""
import hashlib
import json
from pathlib import Path
import re
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PIN = "054b10a3873ea41496feec122b2cefa41488f2fdfb2d6a94e76366f857b7430a"


def require(test, msg):
    if not test:
        raise ValueError(msg)


def copy(source, target, key):
    raw = source.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == key, "Wrong review input " + source.name)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(raw)


def reproduce(temp):
    dest = temp/HERE.relative_to(ROOT)/"review"
    copies = HERE/"review"
    raw = (copies/"SHA256SUMS").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == PIN, "Different review")
    for line in raw.decode().splitlines():
        digest, name = line.split()
        copy(copies/name, dest/name, digest)
    for entry in json.loads((dest/"manifest.txt").read_bytes())["files"]:
        name = entry["path"]
        copy(ROOT/name,temp/name,entry["sha256"])

    for name in ("probes","boundary","build","wynn","relax"):
        started = time.monotonic()
        text = subprocess.check_output([sys.executable,"-BS",name+".py"],cwd=dest,text=True,
                                       stdin=subprocess.DEVNULL)
        print(name, round(time.monotonic()-started,2),"elapsed seconds",flush=True)
        if name in ("probes","boundary"):
            table = "path-cases.txt" if name=="probes" else "edge-cases.txt"
            require((dest/table).read_bytes()==(copies/table).read_bytes(),"Different "+table)
        record = "measured" if name=="build" else name
        def stable(lines):
            for row in lines.splitlines():
                if not row or row.startswith(("python3 -B", "Python CPU", "CPU ", "Child CPU")):
                    continue
                if name=="build" and not row.startswith(("Tied width-one", "Q3+Q4", "Local charge",
                                                        "Q9 witness", "Generated Q8", "C++ screen")):
                    continue
                yield re.sub(r"(Pinned inputs checked 45) Python .*", r"\1", row)
        expected = list(stable((copies/(record+".txt")).read_text()))
        found = list(stable(text))
        require(expected and found==expected, name + " differs: " +
                str([(a,b) for a,b in zip(expected,found) if a!=b])[:320]+
                f" ({len(found)} of {len(expected)} rows)")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    with TemporaryDirectory() as d:
        reproduce(Path(d).resolve())
    used = resource.getrusage(resource.RUSAGE_CHILDREN)
    print("All five review controls agree.", round(used.ru_utime+used.ru_stime,3), "child CPU seconds")
