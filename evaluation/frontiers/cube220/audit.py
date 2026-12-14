"""Validate packaged solver records, prior headers and expected negative controls."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy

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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=ROOT.parent / "cube221")
    args = parser.parse_args()
    names = set()
    for row in (ROOT / "SHA256SUMS").read_text().splitlines():
        expected, filename = row.split("  ", 1)
        require(filename == Path(filename).name and filename not in names, "invalid file list")
        require(sha256((ROOT / filename).read_bytes()).hexdigest() == expected, "wrong digest " + filename)
        names.add(filename)
    expected = {"catalogue.cpp", "verify111.cpp", "support.hpp", "join111.hpp", "controls.cpp",
                "reductions.py", "replay.py", "catalogue.log", "join.log", "controls.log", "resources.jsonl", "interval.log"}
    require(expected <= names, "incomplete digest list")
    records = [json.loads(x) for x in (ROOT / "resources.jsonl").read_text().splitlines()]
    for cmd in (["./catalogue220", "catalogue220.txt"], ["./verify111", "catalogue220.txt"]):
        ok = [r for r in records if r["args"] == cmd and r["status"] == 0]
        require(len(ok) == 1 and ok[0]["cpu"] > 0 and ok[0]["rss"] > 0, "missing execution record")
    replay = runpy.run_path(str(ROOT / "replay.py"))
    replay["headers"](args.base)
    catalogue = (ROOT / "catalogue.log").read_text().splitlines()
    join = (ROOT / "join.log").read_text().splitlines()
    check_catalogue = replay["check_catalogue"]
    check_join = replay["check_join"]
    check_catalogue(catalogue)
    interval = (ROOT / "interval.log").read_text().splitlines()
    require(interval[-1] == "Requested interval complete. No full-proof conclusion.", "interval footer")
    require(check_join(interval[:-1], 98200, 98220)[0] == "PARTIAL", "incorrect interval")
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
