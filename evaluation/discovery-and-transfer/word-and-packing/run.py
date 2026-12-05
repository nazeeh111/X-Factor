"""Run one fresh Codex session per arm using the frozen comparison protocol.

Usage: python3 run.py CASE OUTPUT ARM=ENGINE [ARM=ENGINE ...]
Use direct=. for the direct arm. Supply the matching checkout for each native arm.
Requires lsof and same-user process visibility on macOS or Linux. After the timed
session, terminate same-user processes whose cwd and main executable both belong
to the newly created arm directory. This includes native workers in other process
groups. A system interpreter executing a room script falls outside this scope.
"""

import argparse
import ctypes
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = Path(__file__).resolve().parent
ENGINE_FILES = (".agents", "catalog", "docs", "integrations", "research", "research_policy.py", "xfactor.py")
JUDGE_FILES = {"word": "judge-development.py", "packing": "judge.py"}

COMMON="""You are a research specialist in a fresh blind comparison. Work independently on objective.txt. You have 300 seconds wall time including tool calls. Use the shell, existing local software, and your own reasoning. Use only this room; no web, published solutions, other projects, other sessions, or delegation. Source status was checked in advance for both workflows. Work toward the original frontier objective. Save your strongest feasible certificate as candidate.json early and whenever it improves. Check it with python3 grade.py CASE candidate.json. The referee snapshots this file throughout the run. Include your method and limitations briefly in result.md if time permits. Stop before the deadline. There is no human feedback."""
XF="""Use the X Factor research skill in engine/.agents/skills/x-factor/SKILL.md and execute the native research loop. Start with ./engine/research --native --goal-file objective.txt --config config.json --run run. Submit scientific responses with the pending request_id using engine/xfactor.py submit run - and get the next packet. The verifier accepts the same candidate object as a certificate and verifies feasibility in claim scope. No operator questions are needed."""


def prepare_room(case, arm, engine, room):
    room.mkdir(parents=True)
    shutil.copy2(BASE / "grade.py", room / "grade.py")
    shutil.copy2(BASE / JUDGE_FILES[case], room / "judge.py")
    shutil.copy2(BASE / f"{case}.txt", room / "objective.txt")
    (room / "case.txt").write_text(case)
    config = {
        "verifier": [sys.executable, "judge.py"],
        "verifier_scope": "claim",
        "live_research": True,
        "evidence_files": ["objective.txt", "grade.py", "judge.py", "case.txt"],
        "memory": False,
    }
    (room / "config.json").write_text(json.dumps(config))
    instruction = "Use your strongest direct research workflow." if arm == "direct" else XF
    (room / "prompt.txt").write_text(COMMON.replace("CASE", case) + "\n" + instruction)
    if arm != "direct":
        destination = room / "engine"
        destination.mkdir()
        for name in ENGINE_FILES:
            source = engine / name
            if source.is_dir():
                shutil.copytree(source, destination / name, ignore=shutil.ignore_patterns("__pycache__"))
            else:
                shutil.copy2(source, destination / name)


def command(protocol):
    return [
        "codex", "exec", "--ephemeral", "--ignore-user-config", "--skip-git-repo-check",
        "-s", "workspace-write", "-m", protocol["model"],
        "-c", f'model_reasoning_effort="{protocol["reasoning_effort"]}"', "-c", 'web_search="disabled"',
        "--disable", "memories", "--disable", "hooks", "--disable", "multi_agent",
        "--disable", "multi_agent_v2", "--json", "-",
    ]


def collect(proc, candidate, audit, start, deadline):
    seen = set()
    shots = []
    while time.monotonic() <= deadline:
        try:
            data = candidate.read_bytes()
        except FileNotFoundError:
            data = b""
        if data and len(data) <= 1024 * 1024:
            digest = hashlib.sha256(data).hexdigest()
            if digest not in seen:
                seen.add(digest)
                name = digest + ".json"
                (audit / name).write_bytes(data)
                shots.append({"file": name, "seconds": round(time.monotonic() - start, 3)})
        if proc.poll() is not None:
            break
        time.sleep(0.1)
    return shots


def terminate(proc):
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(proc.pid, sig)
        except ProcessLookupError:
            pass
        try:
            proc.wait(timeout=2 if sig == signal.SIGTERM else None)
            return
        except subprocess.TimeoutExpired:
            continue


def process_executable(pid):
    if sys.platform == "darwin":
        buffer = ctypes.create_string_buffer(4096)
        if LIBPROC.proc_pidpath(pid, buffer, len(buffer)) > 0:
            return Path(os.fsdecode(buffer.value))
    elif sys.platform.startswith("linux"):
        try:
            return Path(os.readlink(f"/proc/{pid}/exe"))
        except (FileNotFoundError, PermissionError):
            pass
    else:
        raise RuntimeError("Room process cleanup requires macOS or Linux.")
    return None


LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib") if sys.platform == "darwin" else None


def working_directories():
    # lsof supplies the kernel's cwd, including for children in a new session.
    result = subprocess.run(
        ["lsof", "-nP", "-a", "-u", str(os.geteuid()), "-d", "cwd", "-Fpn0"],
        capture_output=True, check=True,
    )
    pid = None
    for field in result.stdout.split(b"\0"):
        field = field.lstrip(b"\n")
        if field.startswith(b"p"):
            pid = int(field[1:])
        elif field.startswith(b"n/") and pid is not None:
            yield pid, Path(os.fsdecode(field[1:]))


def local_workers(room):
    # Both the kernel cwd and the main executable must be under this fresh room.
    # System interpreters, libraries mapped from the room, and siblings are excluded.
    for pid, cwd in working_directories():
        if cwd.is_relative_to(room):
            exe = process_executable(pid)
            if exe and exe.is_relative_to(room):
                yield pid


def reap_local_workers(room):
    for sig in (signal.SIGTERM, signal.SIGKILL, None):
        workers = list(local_workers(room))
        if not workers:
            return
        if sig is None:
            raise RuntimeError(f"Room executables still running under {room}: {workers}")
        for pid in workers:
            # Re-read the executable immediately before each individual signal.
            exe = process_executable(pid)
            if exe and exe.is_relative_to(room):
                try:
                    os.kill(pid, sig)
                except ProcessLookupError:
                    pass
        time.sleep(0.2)


def run(case, arm, engine, parent, protocol):
    room = (parent / arm).resolve()
    # Refuse to launch a solver if process inspection is unavailable.
    if not process_executable(os.getpid()) or os.getpid() not in dict(working_directories()):
        raise RuntimeError("Room process cleanup requires lsof and access to same-user process information.")
    prepare_room(case, arm, engine, room)
    try:
        run_solver(case, arm, engine, room, protocol)
    finally:
        reap_local_workers(room)


def run_solver(case, arm, engine, room, protocol):
    audit = room.parent / f"audit-{arm}"
    audit.mkdir()
    revision = None
    if arm != "direct":
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=engine, text=True).strip()
    argv = command(protocol)
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")
    env.pop("CODEX_THREAD_ID", None)
    with (
        (room / "prompt.txt").open("rb") as prompt,
        (audit / "events.jsonl").open("wb") as events,
        (audit / "stderr.log").open("wb") as errors,
    ):
        start = time.monotonic()
        proc = subprocess.Popen(argv, cwd=room, stdin=prompt, stdout=events, stderr=errors,
                                env=env, start_new_session=True)
        try:
            shots = collect(proc, room / "candidate.json", audit, start, start + protocol["seconds"])
            timed_out = proc.poll() is None
        finally:
            if proc.poll() is None:
                terminate(proc)
    receipt = {
        "elapsed": round(time.monotonic() - start, 3), "timeout": timed_out,
        "exit": proc.returncode, "shots": shots, "model": protocol["model"],
        "argv": argv, "engine": revision,
    }
    (audit / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(case, arm, receipt["elapsed"], proc.returncode, len(shots), flush=True)
    if proc.returncode and not timed_out:
        raise RuntimeError(f"Codex exited {proc.returncode}. See {audit / 'stderr.log'} and {audit / 'events.jsonl'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=tuple(JUDGE_FILES))
    parser.add_argument("output", type=Path)
    parser.add_argument("arms", nargs="+", metavar="ARM=ENGINE")
    args = parser.parse_args()
    protocol = json.loads((BASE / "protocol.json").read_text())
    allowed = list(protocol["runs"][args.case])
    if args.case == "packing":
        allowed.append("lean")
    engines = {}
    for argument in args.arms:
        arm, separator, engine = argument.partition("=")
        if not separator or not engine or arm not in allowed or arm in engines:
            parser.error(f"Invalid or duplicate arm {argument!r}. Use ARM=ENGINE with arms from {allowed}.")
        engines[arm] = Path(engine).resolve()
    with ThreadPoolExecutor(max_workers=len(engines)) as pool:
        jobs = {arm: pool.submit(run, args.case, arm, engine, args.output.resolve(), protocol)
                for arm, engine in engines.items()}
        failures = []
        for arm, future in jobs.items():
            try:
                future.result()
            except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
                failures.append(f"{args.case}/{arm}: {exc}")
        if failures:
            parser.exit(1, "\n".join(failures) + "\n")


if __name__ == "__main__":
    main()
