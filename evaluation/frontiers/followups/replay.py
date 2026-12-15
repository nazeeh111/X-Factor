"""Report every assigned investigation. No submitted program runs in this replay."""
import argparse
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from observations import HERE, bench, require, windows

NAMES = dict(native="Native", frozen="Frozen", current="Current", record="Record",
             auto="AutoResearch", mathrsi="MathRSI")
ARMS = tuple(NAMES)
PRIMARY = bench.ARMS


def split(group, cutoff):
    return [x for x in group if x["cutoff"] == cutoff]


def count(group, key):
    return sum(x[key] for x in group)


def counts(rows):
    grades = Counter(r["grade"]["level"] for r in rows)
    return " / ".join(str(grades[i]) for i in range(4))


def paired(data, a, b, score, *, omit=None):
    def results(arm):
        return {(x["task"], x["repeat"]): score(x)
                for x in data if x["arm"] == arm and x["task"] != omit}
    first, second = results(a), results(b)
    common = first.keys() & second.keys()
    expected = 2 if "mathrsi" in (a, b) else 2*(len(bench.TASKS) - (omit is not None))
    require(len(common) == expected, "unmatched pair")
    diff = [first[k] - second[k] for k in common]
    return " / ".join(str(n) for n in (
        sum(d > 0 for d in diff), diff.count(0), sum(d < 0 for d in diff)))


def ratio(total, n):
    return f"{total / n:.2f}" if n else "—"


def link(row):
    name = row["label"]
    level = row["grade"]["level"]
    if row["report"]:
        path = "results/" + row["task"] + "/" + name + "/report.md"
    else:
        path = "results/primary/" + row["task"] + "/grades.json"
    suffix = " R" if row["registered"] else ""
    return f"[{name[-2:]} · {level}{suffix}]({path})"


def tables():
    data = list(windows())
    early, final = split(data, bench.FIRST), split(data, bench.CLOCK)
    starts = {x["id"]: x for x in early}
    require(len(starts) == len(final) == 32, "missing assignments")
    grouped = {a: [r for r in final if r["arm"] == a] for a in ARMS}
    disagreements = [r for r in data if any(r["grade"][k] != r["challenge"][k]
                     for k in ("level", "verified", "central_error"))]
    require([(r["task"], r["label"], r["cutoff"], r["grade"]["level"],
              r["challenge"]["level"]) for r in disagreements]
            == [("math", "paper-16", 900, 2, 3)], "review interpretation changed")
    require(all(r["successful"] == r["alternative"] for r in data), "disputed threshold")
    lines = [
        "# What 32 open investigations delivered", "",
        "Each investigator gets up to 2,700 seconds and 240 seconds of child CPU. "
        "Grades refer to the supplied baseline. The [source review](sources.md) addresses prior implications. "
        "A success needs independent verification at level 2 or 3 without a false headline or controller loss. "
        "Grades are ordinal within a task. Each early observation belongs to the same investigation as its final one.", "",
        "| Workflow | Levels 0 / 1 / 2 / 3 at 900 s | Levels at close | Success at 900 s | Success at close | Acknowledged | Ledger match |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: |"]
    for arm, rows in grouped.items():
        n = len(rows)
        start = [starts[r["id"]] for r in rows]
        delivered = sum(r["stop"] == "participant" for r in rows)
        lines.append(f"| {NAMES[arm]} | {counts(start)} | {counts(rows)} | "
                     f"{count(start,'successful')}/{n} | {count(rows,'successful')}/{n} | "
                     f"{delivered}/{n} | {count(rows,'registered')}/{n} |")
    lines += ["", "All 32 started. MathRSI ran only on mathematics. An acknowledgment requires the finish handshake. "
              "At the deadline or a forced command stop the last eligible evidence can still earn credit. "
              "The primary and challenge readings agree on every success. They differ in one of 64 levels. "
              "Math 16 contained working code, while 07 also submitted the completed numerical sweep. "
              "Counting the reviewer’s run would promote Current’s 900-second level from 2 to 3 for that case.", "",
              "## Paired results", "",
              "Entries give wins / ties / losses for the first workflow within the same task and block. "
              "The first two columns compare the binary threshold. The third compares final levels. "
              "The last three compare the threshold at close after leaving out the named task.", "",
              "| Pair | 900 s | Close | Level | Omit math | Omit physics | Omit engineering |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    met = lambda r: int(r["successful"])
    level = lambda r: r["grade"]["level"]
    for a, b in combinations(("current", "native", "frozen", "record", "auto", "mathrsi"), 2):
        loo = ["—"]*3 if b == "mathrsi" else [paired(final, a, b, met, omit=t) for t in bench.TASKS]
        lines.append(f"| {NAMES[a]} vs {NAMES[b]} | {paired(early,a,b,met)} | {paired(final,a,b,met)} | "
                     f"{paired(final,a,b,level)} | " + " | ".join(loo) + " |")
    lines += ["", "In each cell below, read the 900-second level first, then the final level.", "",
              "| Task | Block | Native | Frozen | Current | Record | AutoResearch | MathRSI |",
              "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for t in bench.TASKS:
        for i in (1, 2):
            rows = {r["arm"]: r for r in final if r["task"] == t and r["repeat"] == i}
            grades = [f"{level(starts[rows[a]['id']])} → {level(rows[a])}" if a in rows else "—"
                      for a in ARMS]
            lines.append(f"| {t} | {i} | " + " | ".join(grades) + " |")
    # Svoray (4.8) gives gap one after separating right primitives. Keep the sealed grades.
    implied = {"paper-03", "paper-16", "paper-18", "paper-24"}
    def remains(r):
        return int(r["successful"] and not (r["task"] == "math" and r["label"] in implied))
    require(sum(met(r)-remains(r) for r in data) == len(implied), "review coverage")
    lines += ["", "## Earlier implications", "",
              "Remove the four gap-one observations in the [source review](sources.md). "
              "Retain the primary reader’s treatment of code without a reported outcome. "
              "This test counts the surviving candidate contributions. Priority is unestablished.", "",
              "| Workflow | At 900 s | At close | Charged seconds per result | Charged CPU per result |",
              "| --- | ---: | ---: | ---: | ---: |"]
    for arm, rows in grouped.items():
        first = sum(remains(starts[row["id"]]) for row in rows)
        n = sum(map(remains, rows))
        lines.append(f"| {NAMES[arm]} | {first}/{len(rows)} | {n}/{len(rows)} | "
                     f"{ratio(count(rows,'charged_time'), n)} | {ratio(count(rows,'charged_cpu'), n)} |")
    lines += ["", "Current vs Native, wins / ties / losses at 900 seconds and at close, respectively, "
              f"are {paired(early,'current','native',remains)} and {paired(final,'current','native',remains)}. "
              "Accepting the challenge reader’s execution of math 16 also retains one early Current result. "
              "With no confirmed priority in any field, cost per externally established first result is undefined."]
    lines += ["", "## Cost through closure", "",
              "All numbers are seconds. Investigator time runs from opening to stop. The conservative comparison "
              "charges full time on interruptions and deadlines, and full CPU on incomplete meters. "
              "All costs include failures. The reserved budget charges 2,700 seconds to every assignment. "
              "A dash indicates no finite cost estimate. Matched access does not imply equal actual spend.", "",
              "| Workflow | Reserved | Open | Charged time | Measured CPU | Charged CPU | Failed commands / launches |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for arm, rows in grouped.items():
        lines.append(f"| {NAMES[arm]} | {count(rows,'seconds')} | {count(rows,'elapsed'):.2f} | "
                     f"{count(rows,'charged_time'):.2f} | {count(rows,'measured'):.2f} | "
                     f"{count(rows,'charged_cpu'):.2f} | {count(rows,'failures')}/{count(rows,'launches')} |")
    lines += ["", "### Seconds per independently supported result", "",
              "| Workflow | Reserved | Open | Charged time | Measured CPU | Charged CPU | Later timestamp sensitivity |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for arm, rows in grouped.items():
        n = count(rows, "successful")
        cells = [ratio(count(rows, k), n) for k in ("seconds", "elapsed", "charged_time",
                                                    "measured", "charged_cpu")]
        cells.append(ratio(count(rows, "elapsed") + count(rows, "metadata_drift"), n))
        lines.append(f"| {NAMES[arm]} | " + " | ".join(cells) + " |")
    affected = [r for r in final if r["metadata_drift"] > 0]
    lines += ["", "The controller used the later of the manifest time and the filesystem change time at delivery. "
              f"Export observed a later change time on {len(affected)} manifests "
              f"({count(affected,'metadata_drift'):.2f} seconds in total). All accepted hashes matched. "
              "The last column adds those differences to the observed open times. No value crosses either cutoff "
              "relative to the original delivery. The original change times were folded into the receipt and "
              "cannot be independently recovered. System clock differences, shared CPU and process scheduling "
              "limit timing comparisons.", "",
              "## Individual windows", "",
              "Each link lists the anonymous paper and its level. R marks an exact manifest in an X Factor run. "
              "This only verifies packaging. A question mark means command CPU is incomplete. Setup, "
              "waiting and closure are recorded separately. A dash under Git means the arm had no prescribed Git loop.", "",
              "| Task | Block | Workflow | At 900 s | Final | Stop | Open | CPU | Failed / launched | Git | Setup | Wait | Close |",
              "| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for r in final:
        name = NAMES[r["arm"]]
        start = starts[r["id"]]
        drift = r["metadata_drift"]
        require((r["elapsed"] <= bench.FIRST) == (r["elapsed"] + drift <= bench.FIRST),
                "timestamp sensitivity at early cutoff")
        lines.append(f"| {r['task']} | {r['repeat']} | {name} | {link(start)} | {link(r)} | "
                     f"{r['stop'].replace('_',' ')} | {r['elapsed']:.2f} | "
                     f"{r['measured']:.2f}{'?' if r['censored'] else ''} | "
                     f"{r['failures']}/{r['launches']} | {r['git'] if r['git'] is not None else '—'} | "
                     f"{r['setup']:.2f} | {r['wait']:.2f} | {r['close']:.2f} |")
    lines += ["", "## Review records", ""]
    for task in bench.TASKS:
        lines.append(f"* {task.capitalize()} [primary](results/primary/{task}/REVIEW.md) "
                     f"and [challenge](results/challenge/{task}/REVIEW.md)")
    lines.append("* [Meter and receipts](results/windows.jsonl), [initial files](results/materials.json) "
                 "and [sealed review hashes](readings.json)")
    return "\n".join(lines) + "\n"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true", help="Regenerate results.md")
    args = cli.parse_args()
    target = HERE / "results.md"
    text = tables()
    if args.write:
        target.write_text(text, encoding="utf-8")
    require(target.read_text(encoding="utf-8") == text, "different cost or grade report")
    print("32 assignments, 64 matched observations, six readings and result tables reproduced")


if __name__ == "__main__":
    main()
