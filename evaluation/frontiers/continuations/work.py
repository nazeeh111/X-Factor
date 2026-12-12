"""Participant commands and immutable delivery for the long trial."""
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import resource
import signal
import subprocess
import sys
import time

if __package__:
    from ...replication.participant import capture
else:
    from participant import capture

CPU = 240
TOTAL = 6 * 1024 * 1024
FILE_LIMIT = 32
EVENT_LIMIT = 262144
OUTPUT = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,94}\.(?:c|cc|cpp|h|hpp|py|md|tex|texi|txt|log|json|jsonl|csv|tsv|dat|sage)")
ADMIN = {"events.jsonl":EVENT_LIMIT, "run/state.json":2_000_000}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def version(path):
    try:
        s=path.lstat()
    except FileNotFoundError:
        return None
    return s.st_dev,s.st_ino,s.st_nlink,s.st_size,s.st_ctime_ns,s.st_mtime_ns


class Changing(Exception):
    """The directory or one of its files changed during the observation."""


def bundle(folder, since=0, *, records=False):
    """Collect flat, regular, UTF-8 sources only. Return an error on an ambiguous snapshot."""
    paths = {"report.md": 262144}
    sub = folder/"evidence"
    membership = version(sub)
    if sub.is_symlink() or (sub.exists() and not sub.is_dir()):
        raise ValueError("Use a real evidence directory")
    if sub.exists():
        for p in sorted(sub.iterdir()):
            if (p.name == "__pycache__" and p.is_dir() and not p.is_symlink()):
                continue
            if not OUTPUT.fullmatch(p.name) or len(paths)>FILE_LIMIT:
                raise ValueError("Keep up to 32 flat text files under evidence/. Put binaries in build/.")
            paths["evidence/"+p.name] = TOTAL
    if records:
        paths.update(ADMIN)
    before = {p:version(folder/p) for p in paths}
    result = {}
    size = 0
    for name, limit in paths.items():
        data = capture(folder/name, limit, since)
        if data is None:
            if version(folder/name)!=before[name]:
                raise Changing()
            if (name=="report.md" or name in ADMIN) and before[name] is None:
                continue
            raise ValueError("Oversized, changed or inaccessible file")
        if name not in ADMIN:
            size += len(data)
        if size>TOTAL or b"\0" in data:
            raise ValueError("Deliver UTF-8 sources up to 6 MiB")
        data.decode("utf-8")
        result[name] = data
    if membership!=version(sub) or any(before[p]!=version(folder/p) for p in paths):
        raise Changing()
    return result


def hashes(files):
    return {p:digest(b) for p,b in files.items()}


def meter(data, *, cap=CPU):
    launched, exits = [], []
    total, active, cutoff, forced = 0., None, None, None
    previous = 0.
    for line in data.splitlines():
        item = json.loads(line)
        elapsed = item["elapsed"]
        if not math.isfinite(elapsed) or elapsed<previous:
            raise ValueError("Invalid command timing")
        previous = elapsed
        if item["kind"]=="launch" and active is None:
            launched.append(item)
            active = elapsed
        elif item["kind"]=="exit" and active is not None:
            if item["cpu"]<0 or not math.isfinite(item["cpu"]):
                raise ValueError("Invalid CPU usage")
            exits.append(item)
            total += item["cpu"]
            if item.get("forced") and forced is None:
                forced = active
            if total>cap and cutoff is None:
                cutoff = active
            active = None
        elif item["kind"]!="finish" or active is not None:
            raise ValueError("Unmatched command")
    return dict(cpu_s=total, launches=len(launched), failures=sum(x["code"]!=0 for x in exits),
                active_since=active, overrun_since=cutoff, forced_since=forced,
                censored=active is not None or forced is not None,
                commands=[x["category"] for x,y in zip(launched,exits) if y["code"]==0])


def event(kind, clock, **details):
    with Path("events.jsonl").open("a") as out:
        print(json.dumps(dict(kind=kind,elapsed=time.monotonic()-clock["start"],**details)),file=out)


def finish(clock):
    if not capture(Path("report.md"),262144,clock["utc_ns"]):
        raise ValueError("Write report.md first")
    # Check the file set before the closing event.
    bundle(Path("."),clock["utc_ns"])
    event("finish",clock)
    files = bundle(Path("."),clock["utc_ns"],records=True)
    delivery = Path(".delivery")
    delivery.mkdir(mode=0o700)
    for name, data in files.items():
        dest = delivery/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
    done = delivery/"manifest"
    done.write_text(json.dumps(dict(files=hashes(files),ready=time.monotonic()-clock["start"]),sort_keys=True))
    done.replace("DONE")
    # Do not report success for a late or unusable delivery.
    for _ in range(600):
        if Path("CLOSED").is_file():
            ack = json.loads(Path("CLOSED").read_bytes())
            if ack.get("accepted")==digest(Path("DONE").read_bytes()):
                return
            raise ValueError("Delivery not accepted")
        time.sleep(.05)
    raise ValueError("No controller acknowledgment")


def category(command):
    # Descriptive metering. A ledger still needs a matching registered manifest.
    key = command[0].removeprefix("./")
    rest = command[1:]
    if Path(key).name.startswith("python"):
        while rest and rest[0] in {"-B","-S","-I","-u","-BS"}:
            rest = rest[1:]
        if not rest:
            return "other"
        key, rest = rest[0].removeprefix("./"), rest[1:]
    if key=="engine/xfactor.py":
        return "submit" if rest[:1]==["submit"] else "engine"
    return {"engine/research":"research","public.py":"public","evidence/solve.py":"solver"}.get(key,"other")


def run(command, clock, remaining):
    env = dict(os.environ,OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",
               VECLIB_MAXIMUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
    def bound():
        _,limit = resource.getrlimit(resource.RLIMIT_CPU)
        seconds = max(1,math.ceil(remaining))
        if limit!=resource.RLIM_INFINITY:
            seconds = min(seconds,limit)
        resource.setrlimit(resource.RLIMIT_CPU,(seconds,seconds))

    start = time.monotonic()
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    event("launch",clock,category=category(command),tool=Path(command[0]).name)
    status, child, forced = 124, None, False
    def interrupt(*_):
        raise KeyboardInterrupt
    old = {s:signal.signal(s,interrupt) for s in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP)}
    try:
        child = subprocess.Popen(command,start_new_session=True,env=env,preexec_fn=bound)
        status = child.wait(timeout=max(.001,clock["start"]+clock["budget"]-time.monotonic()-.2))
        forced = status<0
    except (subprocess.TimeoutExpired,KeyboardInterrupt):
        forced = True
    except (OSError,subprocess.SubprocessError) as error:
        status = 127
        print(error,file=sys.stderr)
    finally:
        for s in old:
            signal.signal(s,signal.SIG_IGN)
        if child:
            try:
                os.killpg(child.pid,signal.SIGKILL)
            except ProcessLookupError:
                pass
            child.wait()
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu = after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime
        event("exit",clock,code=status,wall=time.monotonic()-start,cpu=cpu,forced=forced)
        for s,handler in old.items():
            signal.signal(s,handler)
        print(f"Child CPU {cpu:.2f}s. Remaining CPU {max(0, remaining-cpu):.2f}s.",file=sys.stderr)
    return status


def main(args):
    if args==["start"]:
        Path("START").touch(exist_ok=False)
        for _ in range(600):
            if Path("clock.json").is_file():
                break
            time.sleep(.05)
        for name in ("METHOD.md","task.txt"):
            if not Path("clock.json").exists():
                raise ValueError("Missing clock")
            print(Path(name).read_text())
        args = ["time"]
    clock = json.loads(Path("clock.json").read_bytes())
    with Path("worker.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        data = capture(Path("events.jsonl"),EVENT_LIMIT,clock["utc_ns"])
        if data is None and os.path.lexists("events.jsonl"):
            raise ValueError("Bad command log")
        usage = meter(data or b"")
        left = clock["start"]+clock["budget"]-time.monotonic()
        remaining = clock["cpu"]-usage["cpu_s"]
        if (left<=.2 or remaining<0 or usage["censored"]
                or Path("DONE").exists() or Path("CLOSED").exists()):
            raise ValueError("Window closed or command interrupted")
        print(f"{left:.1f}s left. CPU {remaining:.2f}s.",file=sys.stderr)
        if not args or args==["time"]:
            return 0
        if args==["finish"]:
            finish(clock)
            return 0
        if args[0]=="run" and len(args)>1 and remaining>0:
            return run(args[1:],clock,remaining)
        raise ValueError("Use time, run COMMAND ..., or finish")


if __name__=="__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError,ValueError,Changing) as e:
        sys.exit(str(e))
