"""Reconstruct both cutoffs and matched costs without executing participant code."""
import hashlib
import json
from pathlib import Path

import bench

HERE = Path(__file__).resolve().parent
OUT = HERE/"results"


def require(value, why):
    if not value:
        raise ValueError(why)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def instrument(pins, row, materials):
    task, arm = row["task"], row["arm"]
    core = {name.removeprefix("engine/"): sha for name, sha in materials.items()
            if name.startswith("engine/")}
    if arm in pins["engines"]:
        require(bench.stage.digest_map(core) == pins["engines"][arm], "engine revision")
    else:
        require(not core, "unassigned engine")
    supplied = {name.removeprefix("support/"): sha for name, sha in materials.items()
                if name.startswith("support/")}
    require(supplied == pins["inputs"][task], "task material hashes")
    task_name = "frontiers/continuations/"+bench.TASK[task]+".md"
    require(materials["task.txt"] == supplied[task_name], "prompt")
    for name, source in (("work.py", HERE), ("public.py", HERE), ("participant.py", bench.desks.HERE)):
        require(materials[name] == digest((source/name).read_bytes()), name)
    method = {name.removeprefix("method/"): sha for name, sha in materials.items()
              if name.startswith("method/")}
    if arm == "mathrsi":
        require(method == pins["mathrsi"]["files"], "wrong MathRSI material")
    elif arm == "auto":
        raw = read(bench.desks.ARCHIVE/"baseline.json")["files"]
        source = {x["path"].removeprefix(".agents/skills/autoresearch/"): x["sha256"] for x in raw}
        require(method == source, "wrong AutoResearch material")
    else:
        require(not method, "unexpected method files")


def timeline(record, log):
    plan = record["plan"]
    require(record["state"] == "sealed", "unsealed window")
    duration = record["duration_s"]
    require(0 <= duration <= plan["seconds"], "late window")
    usage = bench.work.meter(log, cap=plan["cpu"])
    require(digest(log) == record["meter_sha256"] and usage == record["usage"], "meter mismatch")
    prefixes = {}
    data = b""
    for event in log.splitlines(keepends=True):
        data += event
        prefixes[digest(data)] = data
    frames = record["frames"]
    prev, start = b"", -1
    for f in frames:
        require(start <= f["time"] <= duration, "non-monotone frame time")
        start = f["time"]
        key = f["artifacts"].get("events.jsonl")
        observed = prefixes[key] if key else prev
        require(observed.startswith(prev), "changed observation")
        f["usage"] = bench.work.meter(observed)
        prev = observed
    endpoints = [bench.eligible(frames, duration, limit, usage)
                 for limit in (plan["first"], plan["seconds"])]
    require(endpoints == record["endpoints"], "wrong eligibility")
    require(not usage["censored"] or record["stop"] == "interrupted_command", "unreported loss")
    return [next((f for f in reversed(frames) if f["time"]==stamp), None) for stamp in endpoints]


def scientific(frame):
    return {name: sha for name, sha in (frame or {}).get("artifacts", {}).items()
            if name not in bench.work.ADMIN}


def admitted(grade, record):
    require(type(grade["level"]) is int and grade["level"] in range(4), "grade level")
    require(type(grade["central_error"]) is bool and grade["reason"].strip(), "missing justification")
    return (grade["level"] >= 2 and not grade["central_error"] and
            not record["invalid"] and record["stop"] != "interruption")


def windows():
    pins = bench.pins()
    initial = read(OUT/"materials.json")
    frames = [json.loads(s) for s in (OUT/"windows.jsonl").read_bytes().splitlines()]
    require([r["plan"] for r in frames] == bench.matrix(), "wrong trial order")
    seen = set()
    for r in frames:
        plan = r["plan"]
        task = plan["task"]
        material = initial[r["materials"]]
        require(bench.stage.digest_map(material) == r["materials"], "changed material")
        instrument(pins, plan, material)
        cuts = timeline(r, r["meter"].encode())
        for limit, label, frame, history in zip((plan["first"], plan["seconds"]), r["labels"],
                                                  cuts, r["registrations"], strict=True):
            require((task, label) not in seen, "duplicate label")
            seen.add((task, label))
            folder = OUT/task/label
            expected = scientific(frame)
            require(bench.desks.inventory(folder) == expected, "different submission")
            require(not (frame or {}).get("error") or not expected, "invalid observation")
            ledger = (frame or {}).get("artifacts", {}).get("run/state.json")
            require(bool(ledger) == (history is not None), "registration mismatch")
            registered = bool(expected and any(
                h["files"] == expected and h["status"] == "unresolved"
                and h["detail"] == "Manifest matches. Independent scientific review remains pending."
                for h in history or ()))
            yield r, limit, label, registered
    require(len(seen) == 52, "missing observations")


def review():
    outcomes = {}
    for record, limit, label, registered in windows():
        plan = record["plan"]
        task = plan["task"]
        if task not in outcomes:
            outcomes[task] = read(OUT/task/"grades.json")
        grade = outcomes[task].pop(label)
        ok = admitted(grade, record)
        if grade["level"]:
            require((OUT/task/label/"report.md").is_file(), "credit without a report")
        usage = record["usage"]
        yield dict(plan, cutoff=limit, label=label, stop=record["stop"],
                   report=(OUT/task/label/"report.md").is_file(), registered=registered,
                   steps=record.get("git_steps"), elapsed=record["duration_s"],
                   setup=record["setup_s"], close=record["close_s"], wait=record["wait_s"],
                   measured=usage["cpu_s"], censored=usage["censored"],
                   charged=plan["cpu"] if usage["censored"] else usage["cpu_s"],
                   failures=usage["failures"], commands=usage["launches"],
                   successful=ok, **grade)
    require(not any(outcomes.values()), "unexpected grade")


NAMES = {"native":"Direct", "frozen":"Public X Factor", "record":"Revised X Factor",
         "auto":"AutoResearch", "mathrsi":"MathRSI"}


def cost(total, count):
    return f"{total/count:.2f}" if count else "—"


def counts(group):
    return " / ".join(str(sum(x["level"] == n for x in group)) for n in range(4))


def table():
    data = list(review())
    end = [r for r in data if r["cutoff"] == r["seconds"]]
    early = {r["id"]:r for r in data if r["cutoff"] == r["first"]}
    lines = ["# All long windows", "",
        "The primary threshold is level 2, without a false central assertion or loss of controller integrity. "
        "An interrupted foreground command permits only earlier eligible work. "
        "Both observations are from one investigator. Each level uses its own discipline’s scale.", "",
        "| Assignment | At 600 s, L0 / L1 / L2 / L3 | At closure, L0 / L1 / L2 / L3 | Primary / assigned | Final report | Incomplete CPU |",
        "| --- | --- | --- | ---: | ---: | ---: |"]
    for arm,name in NAMES.items():
        rows = [r for r in end if r["arm"]==arm]
        base = [early[r["id"]] for r in rows]
        n = sum(x["successful"] for x in rows)
        lines.append(f"| {name} | {counts(base)} | {counts(rows)} | {n}/{len(rows)} | "
                     f"{sum(x['report'] for x in rows)} | {sum(x['censored'] for x in rows)} |")
    lines.extend(["", "MathRSI has only the two additional C1 windows. It is outside the four-arm comparison. "
        "Assigned seconds per primary result include every scheduled trial. Observed time starts at opening. "
        "Charged CPU uses the full 240 seconds when a foreground exit is missing or forced, even if a lower "
        "measurement exists. Setup, scheduling delays, closure and independent review are separate. "
        "Dashes indicate undefined cost at zero successes. The times are seconds.","",
        "| Assignment | Assigned | Open | Recorded CPU | Charged CPU | Assigned per result | Open per result | Charged CPU per result |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for arm,name in NAMES.items():
        rows = [r for r in end if r["arm"]==arm]
        n = sum(r["successful"] for r in rows)
        assigned,elapsed,cpu,charged = [sum(r[k] for r in rows) for k in ("seconds","elapsed","measured","charged")]
        lines.append(f"| {name} | {assigned} | {elapsed:.2f} | {cpu:.2f} | {charged:.2f} | "
                     f"{cost(assigned,n)} | {cost(elapsed,n)} | {cost(charged,n)} |")
    lines.extend(["", "## Matched comparisons", "",
        "Read a pair within the same task and block. Differences compare ordinal levels within the question. "
        "No summing of raw scientific units across tasks. All four primary assignments agree on whether the common "
        "endpoint was reached in each matched block.", "",
        "| Task | Block | Direct | Public X Factor | Revised X Factor | AutoResearch |",
        "| --- | --- | ---: | ---: | ---: | ---: |"])
    for task in bench.TASK:
        for block in (1,2):
            subset = {r["arm"]:r for r in end if r["task"]==task and r["repeat"]==block}
            group = [subset[arm] for arm in bench.BASE]
            require(len({r["successful"] for r in group})==1, "revisit paired conclusion")
            lines.append(f"| {task} | {block} | "+" | ".join(str(x["level"]) for x in group)+" |")
    lines.extend(["", "## Ledger and cost detail", "",
        "Each link opens the eligible report or, in its absence, the submitted source directory. "
        "The number is the level. The suffix R means the eligible X Factor ledger matched the exact file hashes. "
        "The registration verifier checks packaging only. A question mark marks censored command CPU. "
        "Failure counts include unsuccessful child processes, including probes. Method adherence cannot be inferred "
        "solely from the assigned workflow.", "",
        "| Task | Block | Assignment | 600 s | Final | Stop | Open | CPU | Failed / launched | Setup | Wait | Close |",
        "| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    def label(row):
        key = row["label"]
        rel = f"results/{row['task']}/{key}"
        if row["report"]:
            rel += "/report.md"
        elif not (HERE/rel).exists():
            rel = f"results/{row['task']}/grades.json"
        suffix = " R" if row["registered"] else ""
        return f"[{key[-2:]} · {row['level']}{suffix}]({rel})"
    for r in end:
        lines.append(f"| {r['task']} | {r['repeat']} | {NAMES[r['arm']]} | {label(early[r['id']])} | "
                     f"{label(r)} | {r['stop'].replace('_',' ')} | {r['elapsed']:.2f} | "
                     f"{r['measured']:.2f}{'?' if r['censored'] else ''} | {r['failures']}/{r['commands']} | "
                     f"{r['setup']:.2f} | {r['wait']:.2f} | {r['close']:.2f} |")
    lines.extend(["", "## Review trail", "",
        "Ledger entries and commit counts are operational evidence. The absence of a registered finding is retained. "
        "See the individual review decisions for the scope of every result and the duplicated work across reports.", ""])
    for t in bench.TASK:
        lines.append(f"- [{t} technical review](results/{t}/REVIEW.md) and [individual decisions](results/{t}/grades.json)")
    lines.append("- [Second reading of disputed thermal claims](results/P1/second/REVIEW.md)")
    lines.append("- [Ordered receipts and metering](results/windows.jsonl) and [input inventories](results/materials.json)")
    return "\n".join(lines)+"\n"


def main():
    import argparse
    from audit import AUDITS, materialize
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate the tables from pinned receipts")
    args = parser.parse_args()
    for task in AUDITS:
        print(task, len(materialize(task)), "verified review digests")
    path = HERE/"results.md"
    body = table()
    if args.write:
        path.write_text(body, encoding="utf-8")
    require(path.read_text(encoding="utf-8") == body, "incorrect result tables")
    print("26 scheduled windows, 52 cutoff assignments, all eligible files and grade decisions checked")


if __name__=="__main__":
    main()
