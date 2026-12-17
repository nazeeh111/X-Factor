"""Validate packaged solver records, prior headers and expected negative controls."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy
import re

ROOT = Path(__file__).resolve().parent


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def rejected(parser, lines):
    try:
        parser(lines)
    except ValueError:
        return
    raise ArithmeticError("accepted damaged log")



def check_wider(lines, join):
    groups, summary = [], []
    for row in join:
        if row.startswith("Group "):
            a, e, cap, count, actual = map(int, re.fullmatch(
                r"Group a=(\d+) e=(\d+) cap=(\d+) masks=(\d+) .* exterior=(\d+) survivors 220 0 cpu=\S+",
                row).groups())
            if e >= 51:
                groups.append((a, e, cap, count, actual))
    for row in lines:
        require(not row.startswith("Unresolved"), "widened survivor")
        if row.startswith("Wider "):
            m = re.fullmatch(r"Wider a=(\d+) e=(\d+) cap=(\d+) masks=(\d+) tests=(\d+) "
                             r"exterior=(\d+) edge98=(\d+) survivors220=0 cpu=\S+", row)
            require(m, "bad widened row")
            a, e, cap, count, tests, exterior, low = map(int, m.groups())
            require(tests >= exterior >= low, "invalid widened counts")
            summary.append((a, e, cap, count, exterior))
    require(len(groups) == len(summary) == 3 and lines[-1].startswith("Wider "), "missing widened group")
    for direct, wider in zip(groups, summary):
        require(direct[:4] == wider[:4] and wider[4] >= direct[4], "inconsistent wider test")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=ROOT.parent / "cube221")
    parser.add_argument("--prior", type=Path, default=ROOT.parent / "cube220")
    args = parser.parse_args()
    names = set()
    for row in (ROOT / "SHA256SUMS").read_text().splitlines():
        expected, filename = row.split("  ", 1)
        require(filename == Path(filename).name and filename not in names, "invalid file list")
        require(sha256((ROOT / filename).read_bytes()).hexdigest() == expected, "wrong digest " + filename)
        names.add(filename)
    expected = {"catalogue.cpp", "verify111.cpp", "join111.hpp", "controls.cpp",
                "reductions.py", "replay.py", "catalogue.log", "join.log", "controls.log", "resources.jsonl", "interval.log", "widened.cpp", "widened.py", "widened.log", "roots.cpp", "roots.py", "roots.log"}
    require(expected <= names, "incomplete digest list")
    records = [json.loads(x) for x in (ROOT / "resources.jsonl").read_text().splitlines()]
    for cmd in (["./catalogue219", "catalogue219.txt"], ["./verify219", "catalogue219.txt"]):
        ok = [r for r in records if r["args"] == cmd and r["status"] == 0]
        require(len(ok) == 1 and ok[0]["cpu"] > 0 and ok[0]["rss"] > 0, "missing execution record")
    replay = runpy.run_path(str(ROOT / "replay.py"))
    replay["headers"](args.base, args.prior)
    catalogue = (ROOT / "catalogue.log").read_text().splitlines()
    join = (ROOT / "join.log").read_text().splitlines()
    check_catalogue = replay["check_catalogue"]
    check_join = replay["check_join"]
    check_catalogue(catalogue)
    roots = (ROOT / "roots.log").read_text().splitlines()
    sizes = [tuple(map(int, m.groups())) for x in roots
             if (m := re.fullmatch(r"Verified Q6 n=(\d+) classes=(\d+) labelled=(\d+)", x))]
    require(sizes == [(28, 19774, 763493040), (29, 1939, 58909760), (30, 198, 3340064), (31, 18, 142528), (32, 6, 4454)], "6-face totals")
    require(roots[-1] == "Duplicate and nonminimal representatives rejected.", "6-face negative controls")
    for script in ("widened.py", "roots.py"):
        require(any("release219/" + script in r["args"] and r["status"] == 0 for r in records),
                "missing successful check " + script)
    wide = (ROOT / "widened.log").read_text().splitlines()
    check_wider(wide, join)
    rejected(lambda rows: check_wider(rows, join), wide[:-1])
    rejected(lambda rows: check_wider(rows, join),
             [row.replace("survivors220=0", "survivors220=1") for row in wide])
    interval = (ROOT / "interval.log").read_text().splitlines()
    require(interval[-1] == "Requested interval complete. No full-proof conclusion.", "interval footer")
    require(check_join(interval[:-1], 226536, 226556)[0] == "PARTIAL", "incorrect interval")
    rejected(check_join, interval[:-1])
    print("Coverage, tested masks, width passes, completed pairs, exterior, survivors", check_join(join))
    for tag, check, rows in (("Q7 ", check_catalogue, catalogue), ("Group ", check_join, join)):
        k = next(i for i, row in enumerate(rows) if row.startswith(tag))
        rejected(check, rows[:k] + rows[k + 1:])
        rejected(check, rows[:-1])
    rejected(check_join, join[:-1] + [join[-1][:-1] + "1"])
    rejected(check_join, [x.replace("FULL range", "PARTIAL range") for x in join])
    rejected(check_join, join + ["trailing"])
    print("Saved records agree. Missing groups, truncations, a changed verdict, a false interval and trailing text failed.")


if __name__ == "__main__":
    main()
