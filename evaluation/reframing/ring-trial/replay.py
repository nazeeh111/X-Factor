"""Regrade the two mask handoffs and reproduce each submitted solver in isolation."""

from collections import Counter
from itertools import combinations
from datetime import datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
SIDE = 16
OBSERVED = {"A": (2, 3, 2, 2, 2, 1, 2, 1), "B": (4, 3, 2, 2, 1, 1, 1, 1)}
MODES = {"P": (0, 1), "Q": (0, 1, 8), "R": (0, 1, 2), "S": (0, 1, 4), "T": (0, 2, 4)}


def placements(points):
    return {
        sum(1 << ((offset + direction * x) % SIDE) for x in points)
        for offset in range(SIDE)
        for direction in (1, -1)
    }


def hits(mask, positions):
    return sum((mask & p) == p for p in positions)


def positions(mask):
    return tuple(i for i in range(SIDE) if mask >> i & 1)


def reference():
    pair_modes = [placements((0, distance)) for distance in range(1, SIDE // 2 + 1)]
    candidates = {histogram: set() for histogram in OBSERVED.values()}
    for sites in combinations(range(SIDE), 6):
        mask = sum(1 << i for i in sites)
        profile = tuple(hits(mask, mode) for mode in pair_modes)
        if profile in candidates:
            candidates[profile].add(min(positions(p) for p in placements(sites)))
    answers = {}
    for name, profile in OBSERVED.items():
        classes = sorted(candidates[profile])
        mode, counts = None, []
        if len(classes) > 1:
            options = []
            for option, pattern in MODES.items():
                masks = placements(pattern)
                readings = [hits(sum(1 << i for i in cls), masks) for cls in classes]
                options.append((max(Counter(readings).values()), option, readings))
            _, mode, counts = min(options)
        answers[name] = {"classes": [list(c) for c in classes], "mode": mode, "counts": counts}
    return answers


def score(answer, expected):
    if answer.keys() != expected.keys():
        raise ValueError("Each mask needs a separate answer.")
    fields = {
        f"{name}_classes": actual["classes"] == expected[name]["classes"]
        for name, actual in answer.items()
    }
    for name, actual in answer.items():
        fields[f"{name}_reading"] = all(actual[k] == expected[name][k] for k in ("mode", "counts"))
    return fields


def main():
    expected = reference()
    assert len(expected['A']['classes']) == 3 and len(expected['B']['classes']) == 1
    broken = json.loads(json.dumps(expected))
    broken['A']['classes'].pop()
    assert not all(score(broken, expected).values()), "Missing class escaped the grader"
    timings = json.loads((ROOT / "results.json").read_text())
    assert {r["method"] for r in timings} == {"baseline", "conditional"} and len(timings) == 2
    for row in timings:
        folder = ROOT / row["label"]
        data = (folder / "answer.json").read_bytes()
        assert hashlib.sha256(data).hexdigest() == row["answer_sha256"]
        elapsed = datetime.fromisoformat(row["ready_utc"]) - datetime.fromisoformat(row["dispatch_utc"])
        assert abs(elapsed.total_seconds() - row["seconds"]) < .001
        answer = json.loads(data)
        grades = score(answer, expected)
        assert grades == row["fields"] and row["score"] == sum(grades.values())
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            shutil.copyfile(folder / "solver.py", work / "solver.py")
            fresh = subprocess.check_output(
                [sys.executable, "-I", "-B", "solver.py"], cwd=work, timeout=30, text=True
            )
            assert json.loads(fresh) == answer, folder
        print(row["label"], sum(grades.values()), "/ 4", grades)
    print("Grader rejected a plausible release with a missing feasible mask.")
    print(json.dumps(expected, sort_keys=True))


if __name__ == "__main__":
    main()
