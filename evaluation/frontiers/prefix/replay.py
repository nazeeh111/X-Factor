"""Validate the frozen independent prefix test, optionally replaying it from scratch."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
PROOF = HERE / "review"
MANIFEST = "cb730db5356f4467e57b38bc6ee7dca125307dbb825f527640a7f4571e942c51"


def require(value, why):
    if not value:
        raise ValueError(why)


def reject(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("Invalid proof input accepted")


def pin():
    """Check identities before running the archived code."""
    raw = (PROOF/"proof.sha256").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == MANIFEST, "Different release")
    for line in raw.decode().splitlines():
        sha, name = line.split()
        path = PROOF/name
        require(not path.is_symlink() and hashlib.sha256(path.read_bytes()).hexdigest() == sha,
                "Different " + name)
    earlier = json.loads((PROOF/"lineage.json").read_bytes())["unchanged_from_earlier_reviews"]
    for name, (source, sha) in earlier.items():
        raw = (HERE.parent/source).read_bytes()
        require(raw == (PROOF/"code"/name).read_bytes() and hashlib.sha256(raw).hexdigest() == sha,
                "Shared dependency changed " + name)


def command(work, mode, *flags):
    return [sys.executable, "-BS", str(PROOF/"resume.py"), mode, "--work", str(work), *flags]


def exercise(work):
    pin()
    sys.path.insert(0, str(PROOF))
    import resume
    from audit import intervals

    jobs = resume.read(PROOF/"jobs.json")
    intervals(jobs)
    archive = resume.collect(jobs, [PROOF/"records"])
    info = resume.status(jobs, archive, [])
    require((len(jobs), len(archive), info["masks_covered"], info["masks_pending"],
             info["labelled_residuals"]) == (283, 101, 5787082, 395854, 8), "Unexpected checkpoint")
    reject(intervals, jobs[:-1])
    reject(intervals, jobs + jobs[:1])
    for change in (-1, 1):
        altered = copy.deepcopy(jobs)
        altered[1]["start"] += change
        reject(intervals, altered)

    _, _, row = next(x for x in archive.values() if x[0][-1])
    job = row["job"]
    reject(resume.validate, job, dict(row, proof_id="a"*64))
    reject(resume.validate, job, dict(row, receipt=dict(row["receipt"], exit=1)))
    reject(resume.validate, job, dict(row, receipt=dict(row["receipt"], cmd=["wrong"])))
    lines = row["body"].splitlines(keepends=True)
    found = next(i for i, text in enumerate(lines) if text.startswith("Residual "))
    for i in (found, len(lines)-1):
        text = "".join(lines[:i] + lines[i+1:])
        receipt = dict(row["receipt"], sha256=resume.sha(text.encode()))
        reject(resume.validate, job, dict(row, body=text, receipt=receipt))
    # A successful continuation test on the eight known residuals is insufficient.
    archived = subprocess.run(command(work, "verify"), capture_output=True, text=True)
    require(archived.returncode == 3 and "INCOMPLETE" in archived.stdout
            and "Continuation " in archived.stdout and "Contact check " in archived.stdout,
            "Unexpected verification status\n" + archived.stderr[-700:])
    print("Partial archive, disjoint coverage, incomplete inputs and eight residuals checked.", flush=True)
    return resume, jobs, archive


def cpu():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + r.ru_stime + r.ru_utime


def replay(work, workers):
    # The preparation, control and merge phases are serial. Separate single-process
    # invocations read the same generated inputs and write disjoint, atomic receipts.
    start, cost = time.monotonic(), cpu()
    resume, jobs, archive = exercise(work)
    subprocess.run(command(work, "prepare"), check=True)
    subprocess.run(command(work, "controls", "--extra"), check=True)
    require(not (work/"records").exists(), "Expected an empty record set")
    commands = [command(work, "run", "--fresh", "--shard", f"{i}/{workers}") for i in range(workers)]
    children = []
    try:
        for argv in commands:
            children.append(subprocess.Popen(argv))
    finally:
        codes = [p.wait() for p in children]
    require(codes == [0]*workers, "One or more workers failed " + str(codes))
    subprocess.run(command(work, "verify", "--fresh"), check=True)
    current = resume.collect(jobs, [work/"records"])
    info = resume.status(jobs, current, [])
    require(set(current) == {j["name"] for j in jobs} and info["masks_pending"] == 0
            and info["masks_covered"] == 6182936, "Incomplete replay")
    require(all(value[1] == current[k][1] for k, value in archive.items()), "Earlier job disagrees")
    stable = json.dumps({k: v[1] for k,v in current.items()}, sort_keys=True).encode()
    stats = dict(proof=info["proof_id"], jobs=len(current), masks=info["masks_covered"],
                 residuals=info["labelled_residuals"], previous=len(archive), workers=workers,
                 results_sha256=resume.sha(stable), cpu_s=round(cpu()-cost, 3),
                 wall_s=round(time.monotonic()-start, 3))
    resume.write(work/"reproduction.json", stats)
    print(json.dumps(stats, sort_keys=True), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fresh", type=Path, metavar="NEW_DIRECTORY")
    p.add_argument("--jobs", type=int, choices=range(1, 5), default=1)
    opts = p.parse_args()
    if opts.fresh:
        target = opts.fresh.resolve()
        target.mkdir()
        replay(target, opts.jobs)
    else:
        with tempfile.TemporaryDirectory() as scratch:
            exercise(Path(scratch).resolve())
