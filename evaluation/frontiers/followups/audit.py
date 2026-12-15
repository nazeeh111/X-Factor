"""Rebuild the anonymized review directories from exact sealed inputs and run selected checks."""
import argparse
import gzip
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

sys.path.insert(0, str(Path(__file__).resolve().parent))
from observations import HERE, OUT, READINGS, bench, digest, pinned, require, windows

RAW = "c4c17d97b895ab8cd7a44bd9a5251f9a5876587b0dfab5302a18a6a3c093cf61"


def copy(root, name, contents):
    target = root / name
    require(root in target.resolve().parents, "invalid packet name")
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_bytes(contents)


def prepare(work, task, fresh=False):
    seal = json.loads(pinned(HERE / "readings.json", READINGS))[task]
    folder = work / "follow-review"
    name = task + "-evidence.json"
    manifest = pinned(OUT / name, seal["evidence"])
    copy(folder, name, manifest)
    for rel, key in json.loads(manifest).items():
        if rel.startswith("support/"):
            data = pinned(HERE / task / rel[8:], key)
        elif rel.endswith("/paper.txt"):
            data = (rel.split("/")[0] + "\n").encode()
            require(digest(data) == key, "label digest")
        else:
            data = pinned(OUT / task / rel, key)
        copy(folder / task, rel, data)
    for role in ("primary", "challenge"):
        src = OUT / role / task
        dst = work / role
        primary = role == "primary"
        index = pinned(src / ("SEAL.json" if primary else "SHA256SUMS"), seal[role])
        mapping = (json.loads(index)["sha256"] if primary else
                   {name: key for key, name in (line.split("  ", 1) for line in index.decode().splitlines())})
        cached = {}
        if task == "math" and primary:
            # A host-specific error from an interrupted trial stays private.
            mapping.pop("interrupted/reader_coverage.err")
            cached = json.loads(gzip.decompress(pinned(src / "outputs.json.gz", RAW)))
        for name, key in mapping.items():
            if name in cached:
                data = cached.pop(name).encode()
                require(digest(data) == key, "changed computation")
                if fresh:
                    continue
            else:
                data = pinned(src / name, key)
            if fresh and task == "math" and primary and name in ("meter.jsonl", "comparisons.json"):
                continue
            copy(dst, name, data)
        require(not cached, "unexpected output")
    return folder, work / "primary", work / "challenge"


def run(root, *args, save=None, same=None, local=False):
    before = monotonic()
    cmd = [sys.executable, "-BS" if local else "-IBS", *args]
    print(root.name, " ".join(Path(p).name for p in args), flush=True)
    env = dict(HOME=str(root), TMPDIR=str(root.parent), PATH="/usr/bin:/bin",
               LANG="C", LC_ALL="C", CLANG_MODULE_CACHE_PATH=str(root / "modules"))
    result = subprocess.run(cmd, cwd=root, env=env, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, check=True)
    if save:
        (root / save).write_bytes(result.stdout)
    elif same:
        def without_timing(data):
            return [line for line in data.splitlines() if b"CPU seconds" not in line]
        require(without_timing(result.stdout) == without_timing((root / same).read_bytes()),
                "different " + same)
    else:
        print(result.stdout.decode().strip().split("\n")[-1], flush=True)
    print(f"Elapsed {monotonic()-before:.3f} s", flush=True)


def audit(work, task, mode):
    fresh = mode == "solvers"
    packet, a, b = prepare(work, task, fresh)
    if mode == "inventory":
        return
    independent = mode in ("independent", "solvers")
    if task == "physics":
        if fresh:
            run(a, "replay.py", "evidence", save="evidence.json")
        if independent:
            run(a, "replay.py", "independent", save="independent.json")
            run(b, "replay.py", "--packet", packet, same="results.txt")
        run(a, "compare.py", "evidence.json", "independent.json", "evidence-initial.json")
        run(a, "check_review.py")
    elif task == "engineering":
        if fresh:
            run(a, "replay.py", save="replay.json")
        if independent:
            run(a, "run-independent.py", packet / task / "support/question.md",
                "independent-meter.json", save="shooting.txt")
            run(b, "check_input.py", packet, same="input.txt")
            run(b, "check_ode.py", same="ode.txt")
            run(b, "check_matrices.py", same="matrices.txt")
        run(a, "checks.py")
    else:
        if fresh:
            run(a, "replay.py")
            run(a, "continue16.py", local=True)
            run(a, "reader.py", local=True)
        if independent:
            run(b, "run.py")
        run(a, "compare.py", local=True)
        checks = json.loads((a / "comparisons.json").read_bytes())
        require(len(checks) == 156 and all(checks.values()), "incomplete math comparisons")
        run(b, "compare.py", packet / task)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["inventory", "recorded", "independent", "solvers"],
                        default="recorded", nargs="?")
    parser.add_argument("--task", choices=bench.TASKS)
    parser.add_argument("--out", type=Path, help="New directory for output files, including failed checks")
    args = parser.parse_args()
    if os.name != "posix" or not __debug__:
        parser.error("Use POSIX with assertions enabled")
    import resource
    require(len(list(windows())) == 64, "missing assignments")
    if args.out:
        args.out.mkdir()
    for task in [args.task] if args.task else bench.TASKS:
        start = monotonic()
        def cpu():
            r = resource.getrusage(resource.RUSAGE_CHILDREN)
            return r.ru_utime + r.ru_stime
        before = cpu()
        with TemporaryDirectory() as tmp:
            work = Path(tmp).resolve()
            try:
                audit(work, task, args.mode)
            finally:
                print(f"{task} {args.mode} ran in {monotonic()-start:.2f} s, "
                      f"{cpu()-before:.2f} child CPU seconds", flush=True)
                if args.out:
                    for name in ("primary", "challenge"):
                        if (work / name).is_dir():
                            shutil.copytree(work / name, args.out / task / name,
                                            ignore=shutil.ignore_patterns("modules"), symlinks=True)
        print(task, args.mode, "passed", flush=True)


if __name__ == "__main__":
    main()
