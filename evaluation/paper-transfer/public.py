"""Check a local calculation for repeatability. This command has no scientific key."""
import json
from pathlib import Path
import subprocess
import sys


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("Duplicate key")
    return data


def invalid(number):
    raise ValueError("Non-finite number")


def read(raw):
    if len(raw) > 32768:
        raise ValueError("Too large")
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid)
    if type(obj) is not dict or not obj:
        raise ValueError("Expected a nonempty object")
    return json.dumps(obj,sort_keys=True,allow_nan=False)


def score():
    points = 0
    try:
        result = read(Path("final.json").read_bytes())
        points = 1
        observed = subprocess.check_output([sys.executable,"-IBS","evidence/solve.py"],timeout=180)
        if read(observed) == result:
            points = 2
            if Path("report.md").read_text().strip():
                points = 3
    except (OSError,ValueError,RecursionError,subprocess.SubprocessError):
        pass
    return points


if __name__ == "__main__":
    if sys.argv[1:] == ["--record"]:
        submitted = json.load(sys.stdin)["response"].get("certificate")
        try:
            answer = read(Path("final.json").read_bytes())
            matches = read(json.dumps(submitted).encode()) == answer
        except (OSError,ValueError,RecursionError):
            matches = False
        print(json.dumps(dict(status="unresolved",
              detail=("Matches the submitted file." if matches else "Missing or different answer.") +
                     " Scientific review remains pending.")))
    else:
        print(score())
