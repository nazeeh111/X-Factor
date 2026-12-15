"""Offline replay of exactly the safety-reviewed engineering packet.

Use Python 3.9+ with -IBS. One wheel-free standard-library process at a time.
"""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import resource
import subprocess
import sys
import tempfile
import time

MANIFEST = "cab7a9a2dc0736b86f79024b80250ab3b38a7a3f38abb5e198aa4983d3f16ddc"
SAFETY = "d6c5d81e156bc92b4771dd016a72e64c2680d6b165d2344564e76b671613b031"
HERE = Path(__file__).resolve().parent
RUN = """
import sys, runpy, resource
resource.setrlimit(resource.RLIMIT_CPU, (37, 38))
resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
sys.path.append("evidence")
runpy.run_path(sys.argv[1], run_name="__main__")
"""


def utc():
    return datetime.now(timezone.utc).isoformat()


def digest(data):
    return sha256(data).hexdigest()


def inputs(folder):
    manifest = folder.with_name("engineering-evidence.json").read_bytes()
    if digest(manifest) != MANIFEST or digest((HERE/"SAFETY.md").read_bytes()) != SAFETY:
        raise ValueError("Review or manifest has changed")
    inventory = json.loads(manifest)
    for p in folder.rglob("*"):
        if p.is_symlink():
            raise ValueError("Symlinks are disallowed")
    files = {str(p.relative_to(folder)): p.read_bytes() for p in folder.rglob("*") if p.is_file()}
    if inventory != {k: digest(v) for k, v in files.items()}:
        raise ValueError("Packet differs from safety-reviewed inventory")
    return files


def main(folder):
    start, clock, self0 = utc(), time.monotonic(), time.process_time()
    trace = {"start": start, "manifest_sha256": MANIFEST, "safety_sha256": SAFETY,
             "python": sys.version, "system": sys.platform, "runs": []}
    files = inputs(folder)
    pairs = {}
    child0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    for number in range(1, 21):
        paper = f"paper-{number:02d}"
        case = {k[len(paper)+1:]: v for k, v in files.items() if k.startswith(paper+"/")}
        if case["paper.txt"].decode().strip() != paper:
            raise ValueError(paper)
        case["support/question.md"] = files["support/question.md"]
        key = digest(json.dumps({k:digest(v) for k,v in case.items() if k != 'paper.txt'},sort_keys=True).encode())
        pairs.setdefault(key, []).append(paper)
        sources = sorted(k for k in case if k.endswith(".py"))
        for source in sources:
            with tempfile.TemporaryDirectory(prefix="engineering-audit-") as tmp:
                for k, v in case.items():
                    path = Path(tmp) / k
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(v)
                    if path.read_bytes() != v:
                        raise ValueError(k)
                then = resource.getrusage(resource.RUSAGE_CHILDREN)
                before = time.monotonic()
                run = {"label": paper, "source": source, "sha256": digest(case[source]),
                       "start": utc()}
                try:
                    p = subprocess.run([sys.executable, "-IBS", "-c", RUN, source],
                                       cwd=tmp, stdin=subprocess.DEVNULL, env={"LC_ALL": "C"},
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=75)
                    run.update(status=p.returncode, stdout=p.stdout.decode(), stderr=p.stderr.decode())
                except subprocess.TimeoutExpired:
                    run.update(status="timeout")
                after = resource.getrusage(resource.RUSAGE_CHILDREN)
                run.update(wall_s=time.monotonic()-before, user_s=after.ru_utime-then.ru_utime,
                           system_s=after.ru_stime-then.ru_stime)
                new = {str(p.relative_to(tmp)):p.read_bytes() for p in Path(tmp).rglob("*") if p.is_file()}
                if new != case:
                    raise ValueError("Unexpected file change")
                trace["runs"].append(run)
    child1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    trace.update(end=utc(), groups=pairs, elapsed_s=time.monotonic()-clock,
                 child_user_s=child1.ru_utime-child0.ru_utime, child_system_s=child1.ru_stime-child0.ru_stime,
                 driver_cpu_s=time.process_time()-self0)
    for pair in pairs.values():
        if len(pair) != 2:
            raise ValueError("Unexpected grouping")
        did = lambda label: [(r["sha256"], r["status"], r.get("stdout"), r.get("stderr"))
                             for r in trace["runs"] if r["label"]==label]
        if did(pair[0]) != did(pair[1]):
            raise ValueError("Repeated bytes gave different results")
    print(json.dumps(trace, indent=2, sort_keys=True))
    if len(trace["runs"]) != 40 or any(r["status"] or r["stderr"] for r in trace["runs"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent/"follow-review/engineering")
