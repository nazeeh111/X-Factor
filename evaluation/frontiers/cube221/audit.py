"""Validate saved records and exercise negative controls without rerunning the search."""
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def parse(lines, section):
    balanced = section == "balanced"
    target = [112] if balanced else [111, 112]
    counts = {v: 0 for v in target}
    verdict = {}
    processed = entered = tests = full = 0
    eligible = 0
    for i, line in enumerate(lines):
        require(not line.startswith("Unresolved"), "unresolved candidate in record")
        if line.startswith("Batch "):
            m = re.fullmatch(r"Batch \[(\d+),(\d+)\) a=(\d+) layers=(\d+) cpu=\S+ stages ([0-9 ]+) refined=.*", line)
            require(m and i + 1 < len(lines), "missing batch data")
            first, last, a, number = map(int, m.groups()[:4])
            stages = list(map(int, m[5].split()))
            require(len(stages) == 14, "stage count")
            require(first == processed < last and last - first == number, "coverage gap")
            require(not balanced or first == 0, "extra balanced batch")
            require(a == 56 if balanced else 57 <= a <= 64, "wrong side size")
            entered += stages[0]
            tests += stages[-1]
            processed = last
            m = re.fullmatch(r"Outer v=(\d+) a=(\d+) local=(\d+) by size (\d+) (\d+) by edges.*"
                             r" aggregate checks=(\d+) .* survivors 220\.\.222 0 0 0", lines[i + 1])
            require(m, "missing exterior result")
            v, size, total, left, right, attempts = map(int, m.groups())
            require(v == target[0] and size == a and total == left + right == attempts, "exterior accounting")
            require(stages[-1] >= total and (not balanced or right == 0), "impossible completion count")
            counts[v] += left
            if not balanced:
                counts[v + 1] += right
        if line.startswith("FULL "):
            m = re.fullmatch(r"FULL section=(balanced|large) range=\[0,(\d+)\) total=(\d+) entered=(\d+) cpu=\S+", line)
            require(m and m[1] == section and int(m[2]) == int(m[3]) == processed
                    and 0 < entered <= int(m[4]) <= processed, "missing work")
            eligible = int(m[4])
            full += 1
        if line.startswith("v="):
            m = re.fullmatch(r"v=(111|112) exterior=(\d+) survivors 220\.\.222 0 0 0", line)
            require(m and full == 1 and int(m[1]) not in verdict, "invalid final verdict")
            verdict[int(m[1])] = int(m[2])
    require(full == 1 and verdict == counts, "missing or inconsistent verdict")
    require(lines[-1].startswith("v=112 exterior="), "unexpected text after verdict")
    return processed, eligible, entered, tests, counts


def check_section(section):
    lines = (ROOT / (section + ".log")).read_text().splitlines()
    values = parse(lines, section)
    print(section, "covered, eligible, joined, final tests, exterior by size", values)
    cut = next(i for i, line in enumerate(lines) if line.startswith("Batch "))
    for altered in (lines[:-1], lines[:cut] + lines[cut + 1:],
                    lines[:-1] + [lines[-1][:-1] + "1"]):
        try:
            parse(altered, section)
        except ValueError:
            continue
        raise ArithmeticError("accepted a damaged record")


def main():
    digests = {}
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        require(Path(name).name == name and name not in digests, "bad file list")
        digests[name] = expected
        require(sha256((ROOT / name).read_bytes()).hexdigest() == expected, "digest mismatch for " + name)
    for name in ("verify.cpp", "small.hpp", "faces.hpp", "outer.hpp", "join.hpp", "controls.cpp",
                 "replay.py", "reductions.py", "controls.log", "resources.jsonl", "balanced.log", "large.log"):
        require(name in digests, "missing file " + name)
    logs = [json.loads(s) for s in (ROOT / "resources.jsonl").read_text().splitlines()]
    for section in ("balanced", "large"):
        records = [r for r in logs if r["args"] == ["./verify1", section] and r["status"] == 0]
        require(len(records) == 1, "missing successful execution")
        check_section(section)
    print("Saved records agree. Truncation, a missing batch and a changed verdict were rejected in each section.")


if __name__ == "__main__":
    main()
