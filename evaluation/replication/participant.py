"""One foreground scientific command. The controller separately times and seals the files."""
import fcntl
import hashlib
import stat
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time


def seconds():
    return max(0, clock["start"] + clock["budget"] - time.monotonic())


def event(kind, **details):
    row = dict(kind=kind, elapsed=clock["budget"] - seconds(), **details)
    with Path("events.jsonl").open("a") as output:
        print(json.dumps(row), file=output)


ARTIFACTS = ("final.json", "evidence/solve.py", "report.md", "events.jsonl", "run/state.json")


def limit(name):
    if name == "run/state.json":
        return 2_000_000
    return 32768 if name == "final.json" else 262144


def capture(path, maximum, since_ns=0):
    """Accept a stable regular file only. Missing and oversized endpoints earn no credit."""
    try:
        if path.parent.is_symlink():
            return None
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as stream:
            before = os.fstat(stream.fileno())
            if (not stat.S_ISREG(before.st_mode) or before.st_nlink != 1
                    or before.st_size > maximum or before.st_ctime_ns < since_ns):
                return None
            data = stream.read(maximum + 1)
            if (len(data) == before.st_size and before.st_ctime_ns == os.fstat(stream.fileno()).st_ctime_ns
                    and os.path.samestat(before, path.lstat())):
                return data
    except OSError:
        pass
    return None


def finish():
    # Publish a single immutable selection to the controller, before returning to the participant.
    delivery = Path(".delivery")
    delivery.mkdir(mode=0o700)
    hashes = {}
    for name in ARTIFACTS:
        data = capture(Path(name), limit(name), clock["utc_ns"])
        if data is None:
            continue
        dest = delivery / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        hashes[name] = hashlib.sha256(data).hexdigest()
    temp = delivery / "manifest"
    temp.write_text(json.dumps(hashes, sort_keys=True))
    temp.replace("DONE")


def category(command):
    known = {"public.py": "public", "engine/research": "research", "engine/xfactor.py": "submit",
             "evidence/solve.py": "solver"}
    for part in command:
        if part.removeprefix("./") in known:
            return known[part.removeprefix("./")]
    return "other"


def main(args):
    if not args or args[0] == "time":
        print(f"{seconds():.1f} s left")
        return 0
    with Path("worker.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if seconds() < .2 or Path("DONE").exists():
            raise SystemExit("Window closed")
        if args == ["finish"]:
            if not Path("final.json").is_file():
                raise SystemExit("Missing final.json")
            event("finish")
            finish()
            return 0
        if args[0] != "run" or len(args) < 2:
            raise SystemExit("Use time, run COMMAND..., or finish")
        env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                   MKL_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
        begin = time.monotonic()
        before = resource.getrusage(resource.RUSAGE_CHILDREN)
        event("launch", tool=Path(args[1]).name, category=category(args[1:]))
        status = 124
        try:
            child = subprocess.Popen(args[1:], env=env, start_new_session=True)
        except OSError as exc:
            event("exit", code=127, wall=time.monotonic()-begin, cpu=0.0, error=type(exc).__name__)
            return 127
        try:
            status = child.wait(timeout=max(.001, seconds() - .2))
        except subprocess.TimeoutExpired:
            pass
        finally:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            child.wait()
            after = resource.getrusage(resource.RUSAGE_CHILDREN)
            event("exit", code=status, wall=time.monotonic()-begin,
                  cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime)
        return status


if __name__ == "__main__":
    if sys.argv[1:] == ["start"]:
        Path("START").touch(exist_ok=False)
        for _ in range(600):
            if Path("clock.json").is_file():
                break
            time.sleep(.05)
        if not Path("clock.json").is_file():
            raise SystemExit("No controller clock")
        for item in ("METHOD.md", "task.txt", "change.txt"):
            if Path(item).is_file():
                print(Path(item).read_text())
        sys.argv[1:] = []
    clock = json.loads(Path("clock.json").read_bytes())
    sys.exit(main(sys.argv[1:]))
