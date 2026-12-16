"""Independently check the entire supplied archive, starting with the hardest depth."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

PIN = "002593e0abb0266d461f94b196f7701a90a313117cc02715eee7c3b647dba939"
HERE = Path(__file__).resolve().parent


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def measure():
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.monotonic(), time.process_time() + child.ru_utime + child.ru_stime


def report(phase, start, **info):
    end = measure()
    print(json.dumps(dict(phase=phase, **info,
                          elapsed=round(end[0]-start[0], 6), cpu=round(end[1]-start[1], 6)),
                     sort_keys=True), flush=True)


def cap():
    parent_cap = resource.getrlimit(resource.RLIMIT_CPU)[1]
    x = 480 if parent_cap == resource.RLIM_INFINITY else min(parent_cap, 480)
    resource.setrlimit(resource.RLIMIT_CPU, (x, x))


def trees(depth):
    begin = measure()
    raw = (depth / "cells.jsonl").read_bytes()
    require(sha256(raw).hexdigest() == PIN, "Archive manifest has changed")
    rows = [json.loads(row) for row in raw.splitlines()]
    require([r["q"] for r in rows] == list(range(1, 25)), "Unanticipated depths")
    with TemporaryDirectory(ignore_cleanup_errors=True) as work:
        exe = Path(work).resolve() / "incidence"
        source = HERE / "incidence.cpp"
        subprocess.run(["c++", "-O3", "-std=c++17", "-Wall", "-Wextra", "-pedantic",
                        str(source), "-o", exe], check=True, cwd=work,
                       stdin=subprocess.DEVNULL, preexec_fn=cap)
        report("build", begin, source=sha256(source.read_bytes()).hexdigest())

        def evaluate(q, data, error=None):
            p = subprocess.run([exe, str(q)], input=data, cwd=work,
                               capture_output=True, preexec_fn=cap)
            if error:
                require(p.returncode == 1 and p.stderr.strip() == error and not p.stdout,
                        (q, p.returncode, p.stderr, p.stdout))
                return
            require(p.returncode == 0 and not p.stderr, (q, p.returncode, p.stderr))
            nums = p.stdout.split()
            require(len(nums) == 8 and float(nums[-1]) >= 0, "Unexpected checker output")
            return [int(t) for t in nums[:-1]]

        start = measure()
        evaluate(2, b".\n", b"no cash for origin")
        evaluate(2, b"1 0 1 2\n", b"incomplete tree")
        evaluate(2, b"1 0 0 1\n.\n.\n", b"empty child")
        evaluate(1, b".\n.\n", b"trailing data")
        evaluate(2, b"0 0 1 1\n.\n.\n", b"invalid cut")
        report("invalid_controls", start, refused=5)
        totals = [0]*5
        for row in reversed(rows):
            start = measure()
            q = row["q"]
            with gzip.open(depth / "proofs" / f"{q}.proof.gz", "rb") as f:
                tree = f.read(1+row["size"])
            require(len(tree) == row["size"] and sha256(tree).hexdigest() == row["sha256"],
                    f"Tree changed at {q}")
            n, internal, ordinary, strict, height, points, rerouted = evaluate(q, tree)
            require((n, internal+ordinary+strict, ordinary, strict, height) ==
                    (q, row["nodes"], row["ordinary"], row["strict"], row["depth"]),
                    f"Mismatch at {q}")
            require(ordinary == 1 and ordinary+strict == row["cells"], "Incomplete proof")
            totals = [x+y for x, y in zip(totals, [internal, ordinary, strict, points, rerouted])]
            report("depth", start, q=q, interior=internal, ordinary=ordinary, strict=strict,
                   height=height, diagram_points=points, rerouted=rerouted)
        require(totals[:3] == [191038, 24, 191038], "Missing cases")
    require(not Path(work).exists() or not any(Path(work).iterdir()), "Unchecked temporary files")
    report("all_trees", begin, interior=totals[0], ordinary=totals[1], strict=totals[2],
           diagram_points=totals[3], rerouted=totals[4])


if __name__ == "__main__":
    require(len(sys.argv) == 2, "Expected the depth directory")
    trees(Path(sys.argv[1]).resolve())
