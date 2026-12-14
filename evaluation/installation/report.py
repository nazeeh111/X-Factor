"""Validate the committed runs and print the checkout comparison, with failures."""
from pathlib import Path
import json
import math
import statistics

HERE = Path(__file__).resolve().parent
HEAD = "eecbd0433686a5f947dfbe5b5412ae006ec6dd91"
URL = "https://github.com/nazeeh111/X-Factor.git"
CASES = ("complete", "shallow", "sparse")
OPENING = "9c362ee1fb84edbd5c074358bfe6c378cdd8f2df58eaf69790a8c6d38c5f28bb"


def require(valid, item):
    if not valid:
        raise ValueError(item)


def series(name, rounds, remote, completed):
    rows = [json.loads(line) for line in (HERE / (name + ".jsonl")).read_text().splitlines()]
    require(len(rows) == 3 * rounds, name)
    for i, row in enumerate(rows):
        trial, order = divmod(i, 3)
        case = CASES[(trial + order) % 3]
        require((row["trial"], row["position"], row["kind"]) == (trial, order, case), row)
        require(row["head"] == HEAD and row["remote"] == (URL if remote else None), row)
        require(row["branch"] == (None if name == "pinned" else "codex/project-x-research"), row)
        require(row["success"] is completed and row["opening"] == OPENING, row)
        require(row.get("error") == (None if completed else "PermissionError"), row)
        require(0 < row["pack_bytes"] < row["total_bytes"] and
                0 < row["work_files"] < row["work_bytes"] < row["total_bytes"], row)
        expand = name == "expand" and case == "sparse"
        require(("expand_s" in row) == expand, row)
        intervals = ("clone_s", "exercise_s") + (("expand_s",) if expand else ())
        for field in intervals + ("total_s",):
            require(len(row[field]) == 2 and all(type(t) is float and math.isfinite(t) and
                    t > 0 for t in row[field]), row)
        for unit in range(2):
            require(sum(row[f][unit] for f in intervals) <= row["total_s"][unit] + .00001, row)
    return rows


def report():
    failed = series("pilot", 1, False, False) + series("local", 3, False, False)
    main = series("network", 3, True, True)
    extra = series("pinned", 1, True, True) + series("expand", 1, False, True)
    rows = failed + main + extra
    for case in CASES:
        sizes = {(r["work_files"], r["work_bytes"]) for r in rows if r["kind"] == case}
        require(len(sizes) == 1, "Working files differ")
        group = [r for r in main if r["kind"] == case]
        def median(key, i=None):
            return statistics.median(r[key] if i is None else r[key][i] for r in group)
        print(f'| {case} | {median("work_files")} | {median("total_bytes"):,} |'
              f' {median("pack_bytes"):,} | {median("clone_s",0):.3f} |'
              f' {median("clone_s",1):.3f} | {median("exercise_s",0):.3f} |'
              f' {median("total_s",0):.3f} |')
    print("Openings:", len(rows), "completed:", len(main + extra), "cleanup errors:", len(failed))
    for group in (main, failed, extra, rows):
        print(len(group), "runs, combined elapsed and child CPU seconds",
              *(round(sum(r["total_s"][i] for r in group), 3) for i in range(2)))


if __name__ == "__main__":
    report()
