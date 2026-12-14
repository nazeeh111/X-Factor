"""Observe one desk outside the participant process. No access to grading keys."""
from argparse import ArgumentParser
import math
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory, TemporaryFile
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from desk import CPU, LIMIT, TOKENS, TOTAL_NS, WIRE, final, opening, provide, receipt, valid_request
from supply import check_prices, compact, read, write
from view import decode, digest, require


def spent():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return round(usage.ru_utime+usage.ru_stime, 6)


def calculate(program, remaining, deadline):
    # Standard-library Python is allowed by the experiment. As with the other
    # trials on this host, the participant agrees to work only in its desk.
    before = spent()
    limit = max(1, math.ceil(remaining))

    def caps():
        resource.setrlimit(resource.RLIMIT_CPU, (limit, limit))
        resource.setrlimit(resource.RLIMIT_FSIZE, (LIMIT, LIMIT))

    with TemporaryDirectory() as home, TemporaryFile() as output:
        try:
            result = subprocess.run([sys.executable, "-IBS", "-"], cwd=home,
                                    input=program.encode(), stdout=output, stderr=output,
                                    env={"HOME": home, "PATH": os.defpath}, preexec_fn=caps,
                                    timeout=max(0, (deadline-time.monotonic_ns())/1e9))
            status = result.returncode
        except subprocess.TimeoutExpired:
            status = "timeout"
        output.seek(0)
        body = output.read(LIMIT).decode("utf-8", "replace")
    return dict(status=status, cpu=round(spent()-before, 6), text=body)


def output(calculation):
    return f'Python exit {calculation["status"]}\n{calculation["text"]}\n'


def receive(stem, deadline):
    sent = stem.with_suffix(".sent")
    while time.monotonic_ns() < deadline:
        if sent.is_file() and sent.stat().st_size == 64:
            file = stem.with_suffix(".request")
            require(file.is_file() and not file.is_symlink() and file.stat().st_size <= WIRE,
                    "Wrong request file or size")
            raw = file.read_bytes()
            require(digest(raw) == sent.read_text(), "Changed request")
            command, body = decode(raw)
            require(valid_request(command, body), "Bad request")
            return command, body, digest(raw)
        time.sleep(0.03)
    return None


def acknowledgment(stem, next_stem, checksum, deadline):
    path = stem.with_suffix(".ack")
    while time.monotonic_ns() < deadline:
        if path.is_file() and path.stat().st_size == 67:
            value = path.read_text()
            require(value in ("ok "+checksum, "no "+checksum), "Invalid client acknowledgment")
            return value
        if next_stem.with_suffix(".sent").exists():
            # The client lock was released without confirming the previous reply.
            if not path.exists():
                return None
        time.sleep(0.02)
    return None


def observe(root, key, case, *, allowance=TOTAL_NS, wait=3600):
    start_setup, start_cpu = time.monotonic_ns(), time.process_time_ns()
    root.mkdir()
    desk = root / "desk"
    desk.mkdir()
    check_prices([case], [case["costs"]])
    client = desk / "ask.py"
    shutil.copyfile(HERE / "ask.py", client)
    expected = digest(client.read_bytes())
    state = dict(slot=key, observer=digest(Path(__file__).read_bytes()), client=expected,
                 input=digest(compact(case).encode()), allowance_ns=allowance, events=[],
                 setup_ns=time.monotonic_ns()-start_setup, start=None, clock=None, terminal="waiting")
    left, used = TOKENS, 0.0
    deadline = time.monotonic_ns() + int(wait*1e9)
    write(root / "ready.json", dict(slot=key, client=expected))
    print("Ready", flush=True)
    while True:
        index = len(state["events"])
        stem = desk / f"{index:04d}"
        request = receive(stem, deadline)
        if not index:
            if request is None:
                write(root / "unopened.json", dict(slot=key))
                return
            state.update(start=time.monotonic_ns(), clock=time.time_ns(), terminal="active")
            deadline = state["start"] + allowance
            write(root / "opened.json", dict(slot=key, start=state["start"], wall=state["clock"]))
        elif request is None:
            state["terminal"] = "expired"
            break
        command, data, checksum = request
        seen = time.monotonic_ns() - state["start"]
        event = dict(request=[command, data], request_sha256=checksum, at=seen)
        state["events"].append(event)
        if seen >= allowance:
            state["terminal"] = "expired"
            break
        require(client.is_file() and not client.is_symlink() and digest(client.read_bytes()) == expected,
                "Changed client")
        refs, charge = [], 0
        if index == 0:
            require(command == ["start"] and not data, "Unexpected first request")
            answer = opening(case)
        elif command == ["calc"]:
            trial = event["python"] = calculate(data, CPU-used, deadline)
            used = round(used+trial["cpu"], 6)
            if used > CPU or trial["status"] == "timeout":
                state["terminal"] = "cpu" if used > CPU else "expired"
                break
            answer = output(trial)
        elif command == ["finish"]:
            answer = "Submission received.\n"
        else:
            answer, refs, charge = provide(case, command, left)
        left -= charge
        stamp = time.monotonic_ns() - state["start"]
        if stamp >= allowance:
            state["terminal"] = "expired"
            break
        raw = (receipt(stamp, left, used) + answer).encode()
        with stem.with_suffix(".reply").open("xb") as stream:
            stream.write(raw)
        h = digest(raw)
        with stem.with_suffix(".ready").open("x") as stream:
            stream.write(h)
        offered = time.monotonic_ns() - state["start"]
        ack = acknowledgment(stem, desk / f"{index+1:04d}", h, deadline)
        sent = time.monotonic_ns() - state["start"]
        event.update(stamp=stamp, offered=offered, sent=sent, ack=ack, sha256=h,
                     bytes=len(raw), sources=refs, charge=charge)
        if sent >= allowance:
            state["terminal"] = "expired"
            break
        if (index == 0 or final(command)) and ack != "ok "+h:
            state["terminal"] = "unconfirmed"
            break
        if final(command):
            state["terminal"] = "received"
            break
        with (root / "progress.jsonl").open("a") as stream:
            print(compact(event), file=stream)
    (desk / "closed").touch(exist_ok=False)
    state.update(elapsed=time.monotonic_ns()-state["start"], observer_cpu=time.process_time_ns()-start_cpu)
    write(root / "run.json", state)
    write(root / "done.json", dict(slot=key, digest=digest((root/"run.json").read_bytes())))
    print("Closed", flush=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("key")
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    # Only the prepared neutral desk and expected digest are needed at runtime.
    manifest = read(args.folder / "slots.json")
    require(args.key in manifest, "Unknown trial")
    raw = (args.folder / (args.key+".json")).read_bytes()
    require(digest(raw) == manifest[args.key], "Changed desk")
    observe(args.root.resolve(), args.key, decode(raw))
