"""Challenge the clock, evidence, isolation and the proposed retry of a committed delivery."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence import (HERE, SEAL, bench, compressed, cutoffs, digest, pinned,
                      qualifies, require, restore, windows)

work = bench.work


def reject(fn, *args):
    try:
        fn(*args)
    except (KeyError, ValueError, FileExistsError):
        return
    raise ValueError("Invalid change accepted")


def committed(folder, original, utc):
    """Proposed future observer read. Never move the cutoff or replace a commitment."""
    delivery = folder/".delivery"
    if delivery.is_symlink():
        raise ValueError("Linked delivery")
    for _ in range(2):
        if work.capture(folder/"DONE", 16384, utc) != original:
            raise ValueError("Commitment changed")
        try:
            files = work.bundle(delivery, utc, records=True)
        except work.Changing:
            continue
        require(work.hashes(files) == json.loads(original)["files"], "Bytes changed")
        require(work.capture(folder/"DONE", 16384, utc) == original, "Unstable commitment")
        return files
    raise ValueError("Cannot obtain a stable copy")


def metadata_control(root):
    # Simulate the observed class of failure. The original reason for a timestamp change is unknown.
    delivery = root/".delivery"
    delivery.mkdir()
    target = delivery/"report.md"
    target.write_bytes(b"first observation")
    original = json.dumps({"files":{"report.md":digest(target.read_bytes())},"ready":1.0}).encode()
    (root/"DONE").write_bytes(original)
    version = work.version
    def run(changes):
        reads = []
        def observe(path):
            info = version(path)
            if path == target:
                reads.append(info)
                if len(reads) in changes:
                    return (*info[:-2], info[-2] + 1, info[-1])
            return info
        with patch.object(work, "version", observe):
            return committed(root, original, 0),len(reads)

    saved, reads = run({2})
    require(saved == {"report.md":b"first observation"} and reads == 4, "No recovery")
    reject(run, {2, 4})
    target.write_bytes(b"later observation")
    reject(run, {2})
    target.write_bytes(b"first observation")
    (root/"DONE").write_bytes(original+b" ")
    reject(run, set())


def main():
    result = list(windows())
    index = json.loads(pinned(HERE/"release.json", SEAL))
    data = [json.loads(row) for row in compressed("windows.jsonl",index["windows"]).splitlines()]
    normal = next(r for r in data if r["stop"]=="participant" and len(set(r["endpoints"]))==2)
    for key, value in (("usage",{}), ("duration_s",2701), ("meter",normal["meter"]+"\n"),
                       ("endpoints", normal["endpoints"][::-1]), ("accepted", "0"*64),
                       ("stop","deadline"), ("invalid",["Delivery changed"])):
        reject(cutoffs, dict(deepcopy(normal), **{key:value}), {})
    for name in ("clock.json","report.md","events.jsonl"):
        row = deepcopy(normal)
        row["frames"][-1]["artifacts"][name] = digest(b"later revision")
        reject(cutoffs, row, {})
    for name in ("ready", "mtime_ns", "observed_ctime_ns"):
        row = deepcopy(normal)
        row["delivery"][name] = 10**21
        reject(cutoffs, row, {})

    lost = next(r for r in data if r["stop"]=="interrupted_command")
    reject(cutoffs, dict(deepcopy(lost), stop="participant"), {})
    require(all(f is None or f["time"]<lost["usage"]["forced_since"] for f in cutoffs(lost,{})),
            "Credited a lost command")
    disputed = next(r for r in data if r["invalid"])
    require(cutoffs(disputed,deepcopy(index["rejected"]))==[None,None],"Recovered rejected credit")
    reject(cutoffs, disputed, {})
    reject(cutoffs, disputed, {disputed["plan"]["id"]:dict(ready=0,manifest="0"*64)})
    grade = dict(level=3,verified=True,central_error=False)
    require(qualifies(grade,normal) and not qualifies(grade,disputed),"Bad eligibility")
    for name,value in (("level",1),("verified",False),("central_error",True)):
        require(not qualifies(dict(grade,**{name:value}),normal),"Spurious credit")

    runtime = json.loads(compressed("materials.json",index["materials"]))
    pins = bench.pins()
    def sample(arm):
        return next(r for r in data if r["plan"]["arm"]==arm and r["plan"]["task"]=="math")
    short, current = sample("short"), sample("current")
    bad = dict(runtime[short["materials"]])
    require(set(k for k in bad if bad[k]!=runtime[current["materials"]].get(k))=={bench.SKILL},
            "Instruction contrast not isolated")
    reject(bench.audit, current["plan"], bad, pins)
    bad["earlier-attempt.md"]=digest(b"leak")
    reject(bench.audit, short["plan"], bad, pins)
    with TemporaryDirectory() as workdir:
        root = Path(workdir)
        metadata_control(root)
        restore("math",root/"papers")
        reject(restore,"physics",root/"papers")
        require(not any((root/"papers"/p).exists() for p in ("grades.json","windows.jsonl","METHOD.md")),
                "Unexpected disclosure")
    require(len(result)==64,"Missing observation")
    print("Rejected changed cutoffs, costs, assignments, grades and deliveries. Verified one bounded retry.")


if __name__ == "__main__":
    main()
