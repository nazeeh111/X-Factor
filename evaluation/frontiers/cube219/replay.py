"""Check the 111-vertex extension using two source-built programs."""
import argparse
from contextlib import ExitStack
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "cube221"
HEADERS = {
    "small.hpp": "d5a92d33bf3c93e76ac2b88092e2e1a847864c16e39a7deeb44b7fd675f6bea0",
    "faces.hpp": "435909c561e1ea4cc3755e39d312db7b98bcd000f6e7139b963e0a29f5220d4e",
    "outer.hpp": "a8e240ca40dfa3a0e09d49070b51d4ad59a7b48cc2ab81456679ea5c25818813",
}
PRIOR = ROOT.parent / "cube220"
SUPPORT = "4ac44f51692fb1ed4160c7f44ce0ba464e35f97dc72ee1ed9f52447f323d1d72"
CATALOGUE = "7efa6d25b635a62d531d7d8f0fd273382d2399a21f5fa2315e083dec8dcc8c01"
# First size, edges, orientation cap and number of representatives.
GROUPS = (
    (56, 41, 45, 226546),
    (56, 42, 45, 255321),
    (56, 43, 46, 117801),
    (56, 44, 47, 49345),
    (56, 45, 48, 18907),
    (56, 46, 48, 15626),
    (56, 47, 48, 18209),
    (56, 48, 48, 54584),
    (56, 49, 49, 13062),
    (56, 50, 50, 2273),
    (56, 51, 51, 397),
    (56, 52, 51, 63),
    (55, 46, 42, 1002011),
    (55, 47, 43, 992033),
    (55, 48, 44, 258961),
    (55, 49, 48, 48346),
    (55, 50, 49, 6855),
    (55, 51, 50, 498),
)
TOTAL = sum(group[-1] for group in GROUPS)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(path):
    checksum = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            checksum.update(block)
    return checksum.hexdigest()


def headers(base, prior):
    require(digest(prior / "support.hpp") == SUPPORT, "wrong cube220 support header")
    require(not (prior / "small.hpp").exists(), "unexpected cube220 small header")
    require(not (ROOT / "support.hpp").exists() and not (base / "support.hpp").exists(),
            "unexpected support header")
    for name, signature in HEADERS.items():
        require(digest(base / name) == signature, "wrong cube221 source for " + name)
        require(not (ROOT / name).exists(), "unexpected local header " + name)


def check_data(data):
    require(digest(data) == CATALOGUE, "catalogue digest mismatch")
    with data.open("rb") as stream:
        require(b"56 52 10851019134613218969 435044218502223456\n" in stream,
                "missing 111-product first face")
        require(b"55 46 7500298130761881238 672888099873329769\n" in stream,
                "missing unequal 28 + 27 split")


def check_catalogue(lines):
    rows, totals = [], []
    for line in lines:
        if line.startswith("Q7 "):
            item = re.fullmatch(r"Q7 a=(\d+) e=(\d+) masks=(\d+)", line)
            require(item, "malformed Q7 count")
            rows.append(tuple(map(int, item.groups())))
        if line.startswith("Completed "):
            match = re.fullmatch(r"Completed size=(\d+) final=(\d+) before orientation=\d+ cpu=\S+", line)
            require(match, "malformed catalogue summary")
            totals.append(tuple(map(int, match.groups())))
    require(rows == [(a, e, n) for a, e, _, n in GROUPS], "Q7 strata mismatch")
    require(totals == [(56, 772134), (55, 2308704)], "Q7 totals mismatch")
    require(lines[-1].startswith("Completed size=55 "), "trailing text in catalogue log")


def check_join(lines, first=0, last=TOTAL):
    require(0 <= first < last <= TOTAL, "invalid range")
    expected, offset = [], 0
    for size, edges, cap, number in GROUPS:
        n = min(last, offset + number) - max(first, offset)
        if n > 0:
            expected.append((size, edges, cap, n))
        offset += number
    groups, verdict, coverage = [], None, None
    passed = 0
    eligible = tests = exterior = 0
    for line in lines:
        require(not line.startswith("Unresolved "), "survivor at target")
        if line.startswith("Group "):
            match = re.fullmatch(r"Group a=(\d+) e=(\d+) cap=(\d+) masks=(\d+) entered=(\d+) "
                                 r"tests=(\d+) exterior=(\d+) survivors 220 (\d+) cpu=\S+", line)
            require(match and not coverage, "bad group summary")
            size, edges, cap, number, entered, attempts, count, survivors = map(int, match.groups())
            require(number >= entered and attempts >= count >= survivors,
                    "impossible counts")
            groups.append((size, edges, cap, number))
            eligible += entered
            tests += attempts
            exterior += count
            passed += survivors
        if line.startswith(("FULL ", "PARTIAL ")):
            match = re.fullmatch(r"(FULL|PARTIAL) range=\[(\d+),(\d+)\) total=(\d+) entered=(\d+) "
                                 r"tests=(\d+) exterior=(\d+) cpu=\S+", line)
            require(match and not coverage and groups == expected, "missing or duplicate group")
            coverage = match[1]
            require((coverage == "FULL") == (first == 0 and last == TOTAL), "wrong coverage label")
            require(tuple(map(int, match.groups()[1:])) == (first, last, TOTAL, eligible, tests, exterior),
                    "inconsistent totals")
        if line.startswith("v="):
            match = re.fullmatch(r"v=111 survivors 220 (\d+)", line)
            require(match and coverage and verdict is None, "misplaced verdict")
            verdict = int(match[1])
    require(coverage and verdict == passed == 0, "missing verdict or unresolved case")
    require(lines[-1].startswith("v=111 "), "trailing text after verdict")
    return coverage, last - first, eligible, tests, exterior, passed


def temporary(cleanup, name):
    fd, filename = tempfile.mkstemp(prefix=".cube219-" + name + "-", dir=Path.cwd())
    os.close(fd)
    path = Path(filename)
    cleanup.callback(path.unlink, missing_ok=True)
    return path


def build(cleanup, base, prior, name, sanitize=False):
    output = temporary(cleanup, name)
    flags = ["-std=c++17", "-Wall", "-Wextra", "-I", base, "-I", prior]
    flags += ["-O2", "-fsanitize=undefined", "-fno-sanitize-recover=undefined"] if sanitize else ["-O3"]
    subprocess.run([os.environ.get("CXX", "c++"), *flags, ROOT / (name + ".cpp"), "-o", output], check=True)
    return output


def run(command):
    lines = []
    with subprocess.Popen(command, stdout=subprocess.PIPE, text=True) as child:
        for line in child.stdout:
            print(line, end="", flush=True)
            lines.append(line.rstrip("\n"))
        require(child.wait() == 0, "command failed")
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("small", "controls", "proof", "interval", "all"))
    parser.add_argument("first", type=int, nargs="?")
    parser.add_argument("last", type=int, nargs="?")
    parser.add_argument("--base", type=Path, default=BASE, help="location of the cube221 directory")
    parser.add_argument("--prior", type=Path, default=PRIOR, help="location of the cube220 directory")
    parser.add_argument("--input", type=Path, help="previously generated catalogue for an interval only")
    args = parser.parse_args()
    partial = args.task == "interval"
    if (args.first is not None) != partial or (args.input and not partial):
        parser.error("only interval takes a start index or saved catalogue, and it requires the start")
    first = args.first if partial else 0
    last = args.last if args.last is not None else TOTAL
    require(0 <= first < last <= TOTAL, "interval outside catalogue")
    base = args.base.resolve()
    prior = args.prior.resolve()
    headers(base, prior)
    with ExitStack() as cleanup:
        if args.task in ("small", "controls", "all"):
            subprocess.run([sys.executable, "-IBS", ROOT / "reductions.py"], check=True)
            subprocess.run([build(cleanup, base, prior, "controls", True), "small"], check=True)
            if args.task != "small":
                subprocess.run([build(cleanup, base, prior, "controls")], check=True)
        if args.task in ("proof", "interval", "all"):
            data = args.input
            if data is None:
                data = temporary(cleanup, "masks")
                check_catalogue(run([build(cleanup, base, prior, "catalogue"), data]))
            check_data(data)
            exe = build(cleanup, base, prior, "verify111")
            status = check_join(run([exe, data, str(first), str(last)]), first, last)
            if partial:
                print("Requested interval complete. No full-proof conclusion.")
            else:
                require(status[0] == "FULL", "incomplete join")
                print("The remaining 111-vertex case at 220 edges is excluded. Earlier results are separate premises.")


if __name__ == "__main__":
    main()
