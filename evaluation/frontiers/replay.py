"""Rebuild the public research evidence with no model or network access."""
import argparse
import hashlib
import json
from pathlib import Path
import resource
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
TASKS = ("cube", "physics", "scheduling")


def cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def commands(task, quick, full):
    if task == "cube":
        yield "controls.py", ()
        yield "review/deficits.py", ()
        yield "boundary.py", ()
        if not quick:
            phases = ("reference", "local", "parity", "compare")
            yield "review/run.py", phases + (("ubsan",) if full else ())
    elif task == "physics":
        yield "replay.py", ("--compare-project",)
        yield "review/crosscheck.py", ()
        yield "review/rounding_proof.py", ()
    else:
        args = ("--count-only",) if quick else ("--regenerate",) if full else ()
        yield "replay.py", args
        if not quick:
            yield "review/referee.py", ("--full",) if full else ()


def check(task, name, args):
    directory = HERE / task
    source = directory / name
    begin, start_cpu = time.monotonic(), cpu()
    result = subprocess.run([sys.executable, "-B", "-S", str(source), *args],
                            cwd=directory, stdout=subprocess.PIPE, check=False)
    elapsed, used = time.monotonic()-begin, cpu()-start_cpu
    if result.returncode:
        sys.stderr.buffer.write(result.stdout)
        result.check_returncode()
    if task == "physics" and name == "review/crosscheck.py":
        if json.loads(result.stdout) != json.loads((directory/"review/results.json").read_bytes()):
            raise ValueError("Independent reconstruction differs from the review")
    return dict(task=task, command=[name,*args], exit=result.returncode,
                source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                stdout_sha256=hashlib.sha256(result.stdout).hexdigest(),
                cpu_s=round(used,4), wall_s=round(elapsed,4))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--quick", action="store_true", help="Controls only, omit exhaustive C++ checks")
    mode.add_argument("--full", action="store_true", help="Also sanitize, regenerate and dispatch extreme ties")
    parser.add_argument("--task", choices=TASKS)
    args = parser.parse_args()
    scope = "controls" if args.quick else "full" if args.full else "independent"
    for task in ([args.task] if args.task else TASKS):
        for name, options in commands(task, args.quick, args.full):
            row = check(task, name, options)
            print(json.dumps(dict(row, scope=scope)), flush=True)


if __name__ == "__main__":
    main()
