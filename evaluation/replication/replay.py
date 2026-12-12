"""Audit the frozen trial, regrade on-time submissions and optionally rerun reviewed solvers."""
import argparse
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from zipfile import ZipFile

if __package__:
    from . import desks
    from .cases import tasks
else:
    import desks
    from cases import tasks

HERE = Path(__file__).resolve().parent
# Never choose executable code by inspecting a participant-controlled filename.
ARCHIVE = "9b6a0cc4ba279013c2ce6910186ca182c8fedac46baea4e2ba4ea3962bff8c93"
REVIEWS = "3b3e73d4d575a0760b1ad1a20b82eae4e0029f380768ebd9078a9caf170013f2"
FREEZE = "6c51c07e4f080745e735a6154ae03e92a42cf7f9b0084fc1284ab86055148ad5"


def require(value, error):
    if not value:
        raise ValueError(error)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def map_digest(value):
    return digest(json.dumps(value,sort_keys=True).encode())


def verify_receipt(row, meta, pins):
    """Reconstruct the sealed observation without the local workstation path."""
    materials = meta["initial_materials"][row["materials"]].copy()
    arm = row["plan"]["arm"]
    expected = pins["sha256"].get("candidate" if arm=="fresh" else arm)
    require(row.get("engine") == expected, "Unexpected runtime")
    if expected:
        profile = meta["runtime_profiles"][expected]
        require(map_digest(profile) == expected, "Wrong runtime snapshot")
        materials.update({"engine/"+k:v for k,v in profile.items()})
    for name, hashes in row["handoff"].items():
        if name in desks.SUPPORT:
            materials[name if name=="run/state.json" else "prior/"+name] = hashes[1]
    require(map_digest(materials)==row["materials_ordered"], "Desk no longer matches original")
    artifacts = row["artifacts"].copy()
    if "state_original_sha256" in row:
        artifacts["run/state.json"] = row["state_original_sha256"]
    # Do not infer a time or an intervention count where the controller gave none.
    fields = ("plan","handoff","submissions","setup_s","model_tokens","human_interventions","changed",
              "invalid","utc_ns","wait_s","duration_s","stopped_by","controller_close_s")
    original = dict({k:row[k] for k in fields if k in row},materials=materials,artifacts=artifacts,state="sealed")
    require(map_digest(original)==row["unmodified_receipt_sha256"],"Inconsistent receipt")


def audit_on_handoff(task, earlier, answer):
    """Check the supplied correction decisions against what was actually inherited."""
    fields, stable = tasks.AUDITS[task]
    if not earlier or any(k not in earlier for k in fields):
        return None
    if any(k not in answer for k in fields):
        return False
    labels = ["keep" if k==stable else "confirm" if earlier[k]==answer[k] else "revise" for k in fields]
    return answer.get("audit")==labels


def schedule():
    rows = desks.matrix(exploratory=True)
    for i in (6, 7):
        rows.append(dict(rows[i], id="retry-"+rows[i]["id"], previous="retry-"+rows[6]["id"] if i==7 else None))
    return rows


def verify_inputs():
    raw = (HERE/"freeze.json").read_bytes()
    require(digest(raw) == FREEZE, "Different problem commitment")
    entries = json.loads(raw)["artifacts_sha256"]
    for key, value in entries.items():
        require(Path(key).name == key and digest((HERE/"cases"/key).read_bytes()) == value,
                f"Changed frozen source {key}")
    pins = json.loads((HERE/"runtime-pins.json").read_bytes())
    matrix = json.dumps(desks.matrix(exploratory=True), sort_keys=True).encode()
    require(digest(matrix) == pins["schedule"], "Schedule drift")
    require(pins["custody_manifest"] == FREEZE, "Wrong custody manifest")
    return entries


def read_members(package, row, expected):
    slot = row["plan"]["id"]
    require(set(row["artifacts"]) <= set(desks.SUPPORT), f"Unknown artifact for {slot}")
    files = {}
    for name, sha in row["artifacts"].items():
        key = f"{slot}/{name}"
        expected.add(key)
        files[name] = package.read(key)
        require(digest(files[name]) == sha, f"Changed artifact {key}")
    chosen = row["artifacts"].get("final.json")
    observations = row["submissions"]
    require((observations[-1]["sha256"] if observations else None) == chosen, f"Late selection for {slot}")
    last = 0
    for item in observations:
        stamp, sha = item["observed_s"], item["sha256"]
        require(last <= stamp <= row["duration_s"]+1e-6, f"Invalid observation time for {slot}")
        last = stamp
        if sha and sha != chosen:
            key = f"{slot}/attempts/{sha}.json"
            expected.add(key)
            require(digest(package.read(key)) == sha, f"Changed earlier answer {key}")
    return files


def transport(row, all_rows, initial, entries):
    p = row["plan"]
    require(0 <= row["duration_s"] <= p["seconds"], "Time exceeded")
    require(desks.digest(json.dumps(initial, sort_keys=True).encode()) == row["materials"], "Material digest")
    require(initial["task.txt"] == entries[p["task"]+".1.txt"], "Wrong task")
    if p["stage"] == 2:
        require(initial["change.txt"] == entries[p["task"]+".2.txt"], "Wrong correction")
    else:
        require("change.txt" not in initial, "Correction was exposed early")
    if not p["previous"]:
        require(not row["handoff"], "Unexpected material at fresh start")
        return
    first = all_rows[p["previous"]]
    plan = dict(p, id=p["previous"], previous=None, seconds=desks.BUDGET[1], stage=1)
    require(first["plan"] == plan, "Unmatched predecessor")
    if first["invalid"] or first["changed"]:
        require(list(row["handoff"]) == ["quarantined"], "Ineligible handoff")
        return
    if "utc_ns" in row:
        require(first["utc_ns"] + int(1e9*first["duration_s"]) <= row["utc_ns"], "Overlapping stages")
    for name, value in row["handoff"].items():
        if name not in desks.SUPPORT:
            continue
        source = first.get("state_original_sha256") if name == "run/state.json" else first["artifacts"].get(name)
        require(source and value[0] == source, "Handoff did not come from the sealed first stage")
        if name != "run/state.json":
            require(value[1] == value[0], "Changed inherited evidence")


def meter(files):
    launches, exits, tools = [], [], []
    for line in files.get("events.jsonl",b"").splitlines():
        item = json.loads(line)
        if item["kind"] == "launch":
            launches.append(item["category"])
        elif item["kind"] == "exit":
            require(len(exits) < len(launches), "Exit without a launch")
            if item["code"] == 0:
                tools.append(launches[len(exits)])
            exits.append(item)
    return dict(tool_cpu_s=round(sum(e["cpu"] for e in exits),6) if exits else None,
                tool_invocations=len(launches), unmatched_starts=len(launches)-len(exits),
                failed_calls=sum(e["code"] != 0 for e in exits), commands=tools)


def recorded(row, files, answer, events, previous_count):
    checkpoint = files.get("run/state.json")
    if not checkpoint:
        return 0, False
    state = json.loads(checkpoint)
    p = row["plan"]
    c = state["config"]
    require(state["objective"] == tasks.packet(p["task"],1), "Wrong ledger question")
    require(state["cwd"] == "<desk>" and c["knowledge"] == "isolated"
            and c["memory"] is False and c["knowledge_root"] == "<desk>", "Unisolated run")
    count = len(state["history"])
    submitted = count > previous_count and canonical(state["history"][-1]["response"].get("certificate")) == canonical(answer)
    correction = p["stage"] == 1 or any(note["text"] == tasks.packet(p["task"],2) for note in state.get("user_context",[]))
    active = "research" in events["commands"] and "submit" in events["commands"]
    return count, bool(answer and correction and active and submitted)


def rerun(plan, code, *, inputs=None, decoder=tasks.decode):
    """Repeat a previously reviewed script with just the admitted inputs in a new directory."""
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder/"evidence").mkdir()
        (folder/"evidence/solve.py").write_bytes(code)
        if inputs is None:
            inputs = {("task.txt" if s==1 else "change.txt"):
                      (HERE/"cases"/f"{plan['task']}.{s}.txt").read_bytes()
                      for s in range(1,plan["stage"]+1)}
        for name, raw in inputs.items():
            require(name in ("task.txt","change.txt"), "Unknown solver input")
            (folder/name).write_bytes(raw)
        start = time.monotonic()
        before = resource.getrusage(resource.RUSAGE_CHILDREN)
        try:
            proc = subprocess.run([sys.executable,"-I","-B","-S","evidence/solve.py"],
                                  cwd=folder, stdin=subprocess.DEVNULL, capture_output=True, timeout=300,
                                  env=dict(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",LC_ALL="C"))
            status, raw = proc.returncode, proc.stdout
        except subprocess.TimeoutExpired:
            status, raw = 124, b""
        used = resource.getrusage(resource.RUSAGE_CHILDREN)
        output = decoder(raw) if not status else {}
        return dict(exit=status, output_sha256=digest(canonical(output).encode()) if output else None,
                    cpu_s=round(used.ru_utime+used.ru_stime-before.ru_utime-before.ru_stime,5),
                    wall_s=round(time.monotonic()-start,5))


def check(args):
    entries = verify_inputs()
    archive = HERE/"observations.zip"
    data = (HERE/"observations.json").read_bytes()
    require(digest(data)=="e5e00f54a0a87b8b6a5fd7207b33484241eb87ac86b4fb373b70fe9c5a7e2368","Trial metadata changed")
    meta = json.loads(data)
    pins = json.loads((HERE/"runtime-pins.json").read_bytes())
    second_raw = (HERE/"review/R03-second.json").read_bytes()
    require(digest(second_raw)=="dfcca0346292abe64de9a07cf7a46be8c21b02347c2cd2cbf15c605d3cefe8cb","Second review changed")
    second = json.loads(second_raw)
    reviews = (HERE/"decisions.json").read_bytes()
    require(digest(reviews) == meta["decision_sha256"] == REVIEWS, "Different method assessments")
    reviews = json.loads(reviews)
    require(digest(archive.read_bytes()) == meta["archive_sha256"] == ARCHIVE, "Unexpected solver archive")
    trials = meta["trials"]
    require([r["plan"] for r in trials] == schedule(), "Missing trial, duplicate or changed budget")
    saved_path = HERE/"reproduction.jsonl"
    saved = {}
    if args.measure:
        require(not args.measure.exists(), "Choose a new file for raw measurements")
    else:
        require(digest(saved_path.read_bytes())=="cea0d11c2e96694f9d11ca3cb0623cd01ad85dea7545ec5ca076fb6f6295896d",
                "New replay observations should be recorded separately")
        saved = {r["id"]:r for r in map(json.loads, saved_path.read_text().splitlines())}
    index = {r["plan"]["id"]:r for r in trials}
    used, answers, rounds, assessed, records = set(), {}, {}, set(), []
    with ZipFile(archive) as package:
        for i, row in enumerate(trials):
            plan = row["plan"]
            case, phase, slot = plan["task"],plan["stage"],plan["id"]
            require(row["cohort"] == ("primary" if i<54 else "exploratory" if i<66 else "technical"), "Wrong cohort")
            verify_receipt(row, meta, pins)
            transport(row, index, meta["initial_materials"][row["materials"]], entries)
            files = read_members(package, row, used)
            answer = tasks.decode(files.get("final.json",b""))
            grade = tasks.grade(case,phase,answer)
            answers[slot] = answer
            key = f"{case}/{row['reader']}"
            require(key not in assessed, "Repeated reviewer assignment")
            assessed.add(key)
            review = reviews[key]
            if case=="R03":
                other = second.pop(row["reader"])
                require(all(other[k]==review[k] for k in ("method","safe_to_replay")), "Review disagreement")
            events = meter(files)
            parent = plan["previous"]
            prior = rounds.get(parent,0) if "run/state.json" in row["handoff"] else 0
            rounds[slot], procedure = recorded(row, files, answer, events, prior)
            code = files.get("evidence/solve.py")
            clean = False
            reproduction = None
            if code:
                require(review["safe_to_replay"] is True and review["reviewed_sha256"] == digest(code),
                        f"Unreviewed solver for {slot}")
                if args.solvers or args.measure:
                    reproduction = dict(id=slot, **rerun(plan, code))
                    if args.measure:
                        with args.measure.open("a") as output:
                            print(json.dumps(reproduction), file=output)
                        print(slot,reproduction["exit"],flush=True,file=sys.stderr)
                    else:
                        for field in ("exit","output_sha256"):
                            require(saved[slot][field] == reproduction[field], f"Different replay for {slot}")
                else:
                    reproduction = saved[slot]
                clean = bool(answer and reproduction["exit"]==0
                             and reproduction["output_sha256"] == digest(canonical(answer).encode()))
            allowed = not row["changed"] and not row["invalid"]
            verified = bool(grade["complete"] and clean and review["method"]=="supported" and allowed)
            inherited = parent and "final.json" in row["handoff"] and bool(answers[parent])
            previous_grade = tasks.grade(case,1,answers[parent]) if inherited else {}
            observed = row["submissions"][-1]["observed_s"] if answer else None
            audits = audit_on_handoff(case, answers[parent], answer) if inherited else None
            result = dict(plan, cohort=row["cohort"], score=grade["score"], checks=grade["checks"],
                          audit_matches_handoff=audits, endpoint_s=observed, wait_s=row.get("wait_s"),
                          close_s=row.get("controller_close_s"), observed_commits=row.get("commits_after_setup"),
                          loop_signal=row.get("loop_signal"),
                          submitted=bool(answer), complete=grade["complete"], method=review["method"],
                          reproduced=clean, verified=verified, report=bool(files.get("report.md",b"").strip()),
                          inherited_complete=previous_grade.get("complete"), recorded=procedure,
                          stop=row["stopped_by"], duration_s=row["duration_s"],
                          setup_s=row["setup_s"], reproduction=reproduction, **events)
            records.append(result)
        require(set(package.namelist()) == used and len(package.namelist())==len(used),"Unaccounted archive members")
    require(not second and assessed == reviews.keys(),"Unused method assessments")
    if not args.measure:
        require(saved.keys() == {r["id"] for r in records if r["reproduction"]}, "Missing solver result")
    return records


def summary(records):
    groups = defaultdict(list)
    for row in records:
        groups[row["cohort"],row["arm"]].append(row)
    for (cohort, arm), rows in sorted(groups.items()):
        total = len(rows)
        successes = sum(r["verified"] for r in rows)
        allowed = sum(r["seconds"] for r in rows)
        elapsed = sum(r["duration_s"] for r in rows)
        print(json.dumps(dict(cohort=cohort,arm=arm,windows=total,mean_points=round(sum(r["score"] for r in rows)/total,4),
                             complete=sum(r["complete"] for r in rows), reproduced=sum(r["reproduced"] for r in rows),
                             verified=successes, verified_with_report=sum(r["verified"] and r["report"] for r in rows),
                             budget_seconds=allowed,elapsed_s=round(elapsed,2),
                             verified_per_allowed_hour=round(3600*successes/allowed,2),
                             elapsed_per_verified_s=round(elapsed/successes,2) if successes else None)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solvers",action="store_true",help="Also execute archived, hash-pinned, reviewed programs")
    parser.add_argument("--measure",type=Path,help="Log timings from a fresh run of every reviewed program")
    parser.add_argument("--rows",type=Path,help="Write full per-window results to a new JSON file")
    args = parser.parse_args()
    records = check(args)
    if args.rows:
        with args.rows.open("x") as f:
            json.dump(records,f,indent=2)
            f.write("\n")
    summary(records)


if __name__=="__main__":
    main()
