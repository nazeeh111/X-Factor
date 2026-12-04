"""Replay frozen decisions, proof submissions and externally recorded run windows."""

import argparse
import hashlib
import math
import sys
from pathlib import Path, PurePosixPath
from zipfile import BadZipFile, ZipFile

from referee import Referee, load_unique


LIMIT = 90
ARMS = ("direct", "xfactor")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(content):
    return hashlib.sha256(content).hexdigest()


def load_case(archive, members, prefix):
    base = prefix + "/"
    listed = {}
    for line in archive.read(base + "SHA256SUMS").decode().splitlines():
        if line.strip():
            expected, name = line.split(maxsplit=1)
            require(name not in listed, f"{prefix}: duplicate hash entry {name}")
            listed[name] = expected
    actual = {path[len(base):] for path in members if path.startswith(base)}
    require(actual == set(listed) | {"SHA256SUMS"}, f"{prefix}: incomplete packet hash list")
    for name, expected in listed.items():
        require(digest(archive.read(base + name)) == expected, f"{prefix}/{name}: hash mismatch")
    return Referee(load_unique(archive.read(base + "campaign.json")))


def grade(root, run, referee):
    relative = run["artifact"]
    if relative is None:
        require(run["sha256"] is None, "missing artifact has a recorded file hash")
        return False, "missing"
    path = (root / relative).resolve()
    require(path.is_relative_to(root) and not Path(relative).is_absolute(), "artifact outside study")
    content = path.read_bytes()
    require(digest(content) == run["sha256"], f"{relative}: submission hash mismatch")
    try:
        referee.check(load_unique(content))
    except (IndexError, KeyError, TypeError, ValueError) as error:
        return False, f"invalid ({error})"
    return True, "pass"


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def check_window(run, passed):
    start, closed, score = (run[key] for key in ("clock_utc", "closed_seconds", "seconds"))
    require(all(number(n) for n in (start, closed, score)), "invalid external run time")
    require(start > 0 and 0 < closed <= LIMIT and 0 < score <= LIMIT, "outside 90-second window")
    if passed:
        require(score <= closed, "passing artifact arrived after window closed")
    else:
        require(score == LIMIT, "failure must be charged the full 90 seconds")
    return start, start + closed


def verdict(pairs):
    counts = {arm: sum(pair[arm]["accepted"] for pair in pairs) for arm in ARMS}
    totals = {arm: sum(pair[arm]["seconds"] for pair in pairs) for arm in ARMS}
    for arm, other in (ARMS, ARMS[::-1]):
        if counts[arm] == len(pairs):
            twice = all(2 * p[arm]["seconds"] <= p[other]["seconds"] for p in pairs)
            if counts[other] == 0 or twice:
                return f"{arm} decisive"
        if counts[arm] > counts[other]:
            return f"{arm} correctness win"
        if counts[arm] == counts[other] == len(pairs):
            faster = all(p[arm]["seconds"] < p[other]["seconds"] for p in pairs)
            if faster and totals[arm] <= 0.8 * totals[other]:
                return f"{arm} time win"
    return "no win"


def replay(root):
    data = load_unique((root / "results.json").read_bytes())
    archive_path = root / "packets.zip"
    require(digest(archive_path.read_bytes()) == data["packet_archive_sha256"], "packet archive hash mismatch")
    all_windows = []
    rows = []
    studies = data["studies"]
    require([s["name"] for s in studies] == ["original", "confirmation"], "expected both frozen phases")
    with ZipFile(archive_path) as archive:
        filenames = [entry.filename for entry in archive.infolist() if not entry.is_dir()]
        members = set(filenames)
        require(len(members) == len(filenames), "duplicate archive members")
        prefixes = set()
        for study in studies:
            name = study["name"]
            groups = {}
            for run in study["runs"]:
                case, arm = run["case"], run["arm"]
                require(arm in ARMS, f"unknown arm {arm}")
                pair = groups.setdefault(case, {})
                require(arm not in pair, f"duplicate run {name}/{case}/{arm}")
                pair[arm] = run
            require(len(groups) == 2, f"{name}: expected two cases")
            for case, pair in groups.items():
                require(set(pair) == set(ARMS), f"{name}/{case}: incomplete pair")
                require(PurePosixPath(case).name == case and case not in (".", ".."), "invalid case name")
                prefix = f"{name}/{case}"
                prefixes.add(prefix)
                referee = load_case(archive, members, prefix)
                arm_columns = []
                for arm in ARMS:
                    run = pair[arm]
                    passed, status = grade(root, run, referee)
                    require(type(run["accepted"]) is bool and passed == run["accepted"],
                            f"{prefix}/{arm}: recorded acceptance disagrees with regrade ({status})")
                    start, end = check_window(run, passed)
                    all_windows.append((start, end, name, case, arm))
                    arm_columns.append(f"{status}, {run['seconds']:.3f}")
                rows.append([name, case, f"{referee.winner} / {referee.bound}", *arm_columns, ""])
            pairs = list(groups.values())
            summary = [f"{sum(p[a]['accepted'] for p in pairs)}/2, "
                       f"{sum(p[a]['seconds'] for p in pairs):.3f}" for a in ARMS]
            rows.append([name, "total", "", *summary, verdict(pairs)])
        require({"/".join(path.split("/")[:2]) for path in members} == prefixes,
                "archive and results disagree about included cases")
    all_windows.sort()
    for previous, current in zip(all_windows, all_windows[1:]):
        require(previous[1] <= current[0], f"overlapping windows: {previous[2:]} and {current[2:]}")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent,
                        help="directory containing results.json, packets.zip and submissions")
    root = parser.parse_args().root.resolve()
    try:
        rows = replay(root)
    except (BadZipFile, KeyError, OSError, TypeError, ValueError) as error:
        sys.exit(f"Replay failed: {error}")
    headers = ["Study", "Case", "Optimum / loss", "Direct (status, s)", "X Factor (status, s)", "Decision"]
    table = [headers, *rows]
    widths = [max(len(row[i]) for row in table) for i in range(len(headers))]
    for row in table:
        print("  ".join(value.ljust(width) for value, width in zip(row, widths)).rstrip())


if __name__ == "__main__":
    main()
