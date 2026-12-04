"""Show the study clock, bound one command, record a note, or seal a certificate."""
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

DESK = Path(__file__).resolve().parent
CLOCK = json.loads((DESK / "clock.json").read_text())
DEADLINE = CLOCK["start_mono"] + CLOCK["seconds"]
DONE = DESK / "DONE"


def remaining():
    return max(0, DEADLINE - time.monotonic())


def record(event, **data):
    row = dict(event=event, elapsed=CLOCK["seconds"] - remaining(), **data)
    with (DESK / "events.jsonl").open("a") as stream:
        stream.write(json.dumps(row) + "\n")


def run_command(argv):
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1",
               VECLIB_MAXIMUM_THREADS="1", RAYON_NUM_THREADS="1")
    started = time.monotonic()
    record("run", program=Path(argv[0]).name)
    process = subprocess.Popen(argv, cwd=DESK, env=env, start_new_session=True)
    status = 124
    try:
        status = process.wait(timeout=max(0.001, remaining() - 0.35))
    except (KeyboardInterrupt, subprocess.TimeoutExpired):
        pass
    finally:
        for sig in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(process.pid, sig)
            except ProcessLookupError:
                break
            if sig == signal.SIGTERM and process.poll() is None:
                try:
                    process.wait(timeout=0.15)
                except subprocess.TimeoutExpired:
                    pass
        process.wait()
        record("exit", status=status, wall=round(time.monotonic() - started, 4))
    return status


def main(argv):
    mode = argv[0] if argv else "time"
    if mode == "time":
        print(f"{remaining():.1f} seconds remaining")
        return 0
    if mode == "note" and remaining() > 0 and not DONE.exists():
        record("note", text=" ".join(argv[1:])[:600])
        return 0
    with (DESK / "worker.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if remaining() <= 0 or DONE.exists():
            raise SystemExit("Research window has closed.")
        if mode == "seal":
            if not (DESK / "certificate.json").is_file():
                raise SystemExit("Save certificate.json first.")
            record("seal")
            DONE.touch(exist_ok=False)
            return 0
        if mode == "run" and len(argv) > 1:
            return run_command(argv[1:])
        raise SystemExit("Use time, run COMMAND..., note TEXT, or seal.")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
