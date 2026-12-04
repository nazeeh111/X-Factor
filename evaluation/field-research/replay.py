"""Replay the field investigations with their archived inputs and checkers."""

from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
CHECKS = (
    "three-state-relaxation/replay.py",
    "three-state-relaxation/review/check.py",
    "triplet-reduction/check_omega.py",
    "triplet-reduction/check_petkov.py",
    "triplet-reduction/review/check.py",
    "ta32/replay.py",
    "ta32/review.py",
    "bsd-finite-local/replay.py",
    "bsd-finite-local/review/replay.py",
)


def main():
    for relative_path in CHECKS:
        script = HERE / relative_path
        print(f"Checking {relative_path}", flush=True)
        result = subprocess.run(
            [sys.executable, "-B", "-E", "-S", str(script)],
            cwd=script.parent,
            capture_output=True,
        )
        if result.returncode:
            sys.stderr.buffer.write(result.stdout)
            sys.stderr.buffer.write(result.stderr)
            sys.exit(result.returncode)
    print(f"All {len(CHECKS)} field checks passed.")


if __name__ == "__main__":
    main()
