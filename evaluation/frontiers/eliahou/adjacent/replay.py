"""Reproduce the adjacent-generator bound and its independent checks."""
from hashlib import sha256
import os
from pathlib import Path
import re
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

ROOT = Path(__file__).resolve().parent
WIDE = ROOT / "wide"
SMALL = ROOT / "small"
CHECK = ROOT / "check"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pins(folder, manifest):
    for line in (folder/manifest).read_text().splitlines():
        expected, name = line.split()
        item = folder/name
        require(not item.is_symlink() and sha256(item.read_bytes()).hexdigest() == expected,
                "Changed proof input " + name)


def clock():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.monotonic(), time.process_time() + children.ru_utime + children.ru_stime


def run(folder, *args):
    start, before = clock()
    output = subprocess.check_output(args, cwd=folder, text=True, stdin=subprocess.DEVNULL)
    now, after = clock()
    print(Path(args[0]).name, *(args[2:] if args[0] == sys.executable else args[1:3]),
          f"CPU {after-before:.3f}s, elapsed {now-start:.3f}s", flush=True)
    return output


def scripts():
    for name, saved in (("check","checks"), ("four_scan","four_scan"), ("extension_scan","extension_scan")):
        output = run(SMALL, sys.executable, "-BS", name+".py")
        require(output == (SMALL/(saved+".json")).read_text(), "Different " + name)
    for folder, name in ((WIDE,"independent_check"), (WIDE,"supplementary_check"), (WIDE,"crosscheck"),
                         (CHECK,"check"), (CHECK,"full")):
        target = folder/(name + (".out" if folder == WIDE else ".txt"))
        actual = run(folder, sys.executable, "-BS", name+".py")
        # Timings and the original shell's usage report follow the final CPU line.
        expect = target.read_text().split("\nCPU ", 1)[0]
        require(actual.split("\nCPU ", 1)[0] == expect and "\nCPU " in actual,
                "Independent check changed " + name)


def reference(text):
    return [line.split(" cpu=")[0] for line in text.splitlines()]


def counts(rows):
    """Compare the six integer statistics for every offset and generator order."""
    for line in rows:
        if line.startswith("control "):
            continue
        numbers = [int(s) for s in re.findall(r"-?\d+", line)]
        upper = int(line.startswith("upper "))
        require(len(numbers) == 13+upper, "Malformed summary")
        yield [upper+1, *numbers[:6], numbers[-1]]


def compute(work):
    expected = []
    for name, blocks in (("fixed_offset", [(5,10),(11,12)]), ("fixed_upper", [(6,12)])):
        run(work, os.environ.get("CC","cc"), "-O3", "-std=c99", "-Wall", "-Wextra",
            "-pedantic", str(WIDE/(name+".c")), "-o", name)
        for start, end in blocks:
            saved = WIDE/f"{name}_{start}_{end}.out"
            actual = reference(run(work, "./"+name, str(start), str(end)))
            require(actual == reference(saved.read_text()), "DP enumeration differs")
            expected.extend(counts(actual))
    run(work, os.environ.get("CXX","c++"), "-O3", "-std=c++17", "-Wall", "-Wextra",
        "-pedantic", str(ROOT/"series.cpp"), "-o", "series")
    other = [[int(i) for i in s.split()] for s in run(work, "./series").splitlines()]
    require(other == expected and len(other) == 15, "Generating functions disagree with the recurrence")
    totals = tuple(sum(row[i] for row in other) for i in (2,3,4))
    require(totals == (292977,784,72895154), "Incorrect coverage")
    minima = [min(row[-1] for row in other if row[0] == h) for h in (1,2)]
    require(minima == [4,11], "Unexpected minimum")
    print("Cases, tail representatives, occupied starts", *totals, "minima", *minima, flush=True)


def main():
    start, cost = clock()
    for file in ("REVIEW.sha256", "INDEPENDENT.sha256", "INPUTS.sha256"):
        pins(SMALL, file)
    for file in ("independent.sha256", "postinspection.sha256"):
        pins(WIDE, file)
    pins(ROOT, "checks.sha256")
    scripts()
    with TemporaryDirectory() as work:
        compute(Path(work).resolve())
    end, cpu = clock()
    print(f"All numerical controls passed. CPU {cpu-cost:.3f}s, elapsed {end-start:.3f}s.")


if __name__ == "__main__":
    main()
