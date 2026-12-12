"""Participant-facing artifact checks only. The scientific key is off the desk."""
import json
from pathlib import Path
import subprocess
import sys


def unique(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError("Duplicate answer field")
    return obj


def reject_number(value):
    raise ValueError("Use integer literals")


def read(raw):
    data = raw.encode("utf-8") if isinstance(raw, str) else raw
    if len(data) > 32768:
        raise ValueError("Answer exceeds 32768 bytes")
    result = json.loads(data.decode("utf-8"), object_pairs_hook=unique,
                        parse_float=reject_number, parse_constant=reject_number)
    if not isinstance(result, dict) or not result:
        raise ValueError("Supply an object")
    return json.dumps(result, sort_keys=True, allow_nan=False)


def score():
    score = 0
    try:
        proposed = read(Path("final.json").read_bytes())
        score = 1
        replay = subprocess.run([sys.executable, "-I", "-B", "-S", "evidence/solve.py"],
                                stdout=subprocess.PIPE, check=True, timeout=20)
        if read(replay.stdout) == proposed:
            score = 2
            if Path("report.md").read_text().strip():
                score = 3
    except (OSError, ValueError, RecursionError, subprocess.SubprocessError):
        pass
    return score


if __name__ == "__main__":
    if sys.argv[1:] == ["--record"]:
        item = json.load(sys.stdin)["response"].get("certificate")
        # Never turn a file match into a verified claim.
        try:
            same = read(json.dumps(item)) == read(Path("final.json").read_bytes())
        except (OSError, ValueError, RecursionError):
            same = False
        print(json.dumps(dict(status="unresolved",detail=(
            "Candidate matches the current answer. Independent scientific judgment is pending."
            if same else "No matching submitted answer yet. Scientific verification remains pending."))))
    else:
        print(score())
