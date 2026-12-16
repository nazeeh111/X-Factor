"""Rebuild the observer's two cutoffs. Only data and the trusted controller are read."""
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from evaluation.frontiers.followups import bench

OUT = HERE / "results"
WINDOWS = "1f8a9b9caff7489d18fea4fcbeebf06fcf53ebbe1a1bdfbea47fb6bb66f35f6a"
READINGS = "48ce1c2a27930f770b49df270260829c6697f4354285ab06360073af26267513"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def pinned(file, expected):
    require(file.is_file() and not file.is_symlink(), f"Missing or linked {file.name}")
    body = file.read_bytes()
    require(digest(body) == expected, f"Changed {file.name}")
    return body


def number(x):
    return type(x) in (int, float) and math.isfinite(x) and x >= 0


def readings(task, seal):
    data = OUT / "primary" / task
    rival = OUT / "challenge" / task
    inventory = json.loads(pinned(OUT / f"{task}-evidence.json", seal["evidence"]))
    primary = json.loads(pinned(data / "SEAL.json", seal["primary"]))
    other = pinned(rival / "SHA256SUMS", seal["challenge"]).decode().splitlines()
    require(primary["packet"] == seal["packet"], "different blind packet")
    require(primary.get("manifest_sha256", seal["evidence"]) == seal["evidence"],
            "different evidence set")
    alternate = {name: key for key, name in (line.split("  ", 1) for line in other)}
    reviews = []
    for folder, index, key in ((data, primary["sha256"], "grades"), (rival, alternate, "alternate")):
        require(index["grades.json"] == seal[key], "different decisions")
        for name in ("REVIEW.md", "grades.json"):
            pinned(folder / name, index[name])
        grades = json.loads((folder / "grades.json").read_bytes())
        reviews.append(grades)
        for grade in grades.values():
            require(set(grade) == {"level", "verified", "central_error", "reason"}
                    and type(grade["level"]) is int and grade["level"] in range(4)
                    and type(grade["central_error"]) is bool and type(grade["verified"]) is bool
                    and isinstance(grade["reason"], str) and grade["reason"].strip(), "invalid grade")
    for name in bench.inputs(task):
        pinned(HERE / task / name, inventory.pop("support/" + name))
    return inventory, *reviews


def chronology(r):
    """Validate charges and observed prefixes before deciding whether delivery succeeded."""
    plan, duration = r["plan"], r["duration_s"]
    require(r["state"] == "sealed", "unsealed window")
    require(all(number(r[x]) for x in ("duration_s", "utc_ns", "wait_s", "setup_s", "close_s"))
            and 0 < duration <= plan["seconds"], "invalid resource accounting")
    log = r["meter"].encode()
    usage = bench.work.meter(log, cap=plan["cpu"])
    require(usage == r["usage"] and digest(log) == r["meter_sha256"], "wrong meter")
    parts = {}
    prefix = b""
    done = False
    for line in log.splitlines(keepends=True):
        event = json.loads(line)
        require(not done and number(event["elapsed"]), "command after finish")
        if event["kind"] == "exit":
            require(number(event["cpu"]) and number(event["wall"]), "invalid cost")
        else:
            require(event["elapsed"] <= duration, "late command")
        done = event["kind"] == "finish"
        prefix += line
        parts[digest(prefix)] = prefix

    previous, start = b"", -1
    frames = r["frames"]
    for frame in frames:
        now, files = frame["time"], frame["artifacts"]
        require(number(now) and start <= now <= duration, "observations out of order")
        for name, key in files.items():
            require((name in bench.work.ADMIN or name == "report.md" or
                     (name.startswith("evidence/") and bench.work.OUTPUT.fullmatch(name[9:])))
                    and re.fullmatch("[a-f0-9]{64}", key), "unexpected file in observation")
        raw = parts[files["events.jsonl"]] if "events.jsonl" in files else b""
        require(raw.startswith(previous), "shortened history")
        frame["usage"] = bench.work.meter(raw, cap=plan["cpu"])
        start, previous = now, raw
    require(usage["overrun_since"] is None, "CPU overrun")
    endpoints = [bench.prior.eligible(frames, duration, t, usage) for t in (plan["first"], plan["seconds"])]
    require(endpoints == r["endpoints"], "different eligible submission")
    return done, previous, [next((f for f in reversed(frames) if f["time"] == t), None) for t in endpoints]


def timeline(r):
    require(not r["invalid"], "disputed window")
    done, previous, cuts = chronology(r)
    plan, duration, frames, usage = r["plan"], r["duration_s"], r["frames"], r["usage"]
    stop = r["stop"]
    require(stop in ("participant", "interrupted_command", "deadline")
            and usage["censored"] == (stop == "interrupted_command"), "incorrect stop")
    require(done == (stop == "participant"), "incorrect closing event")
    if done:
        m = r["delivery"]
        files = frames[-1]["artifacts"]
        manifest = json.dumps(dict(files=files, ready=m["ready"]), sort_keys=True).encode()
        require(digest(manifest) == r["accepted"] and previous == r["meter"].encode(), "missing acknowledgment")
        require(number(m["ready"]) and m["ready"] <= duration
                and 0 <= (m["mtime_ns"] - r["utc_ns"]) * 1e-9 <= duration,
                "unsubstantiated early close")
        # ctime is mutable after closure. Even the later observed value is in the same window.
        require(0 <= (m["observed_ctime_ns"] - r["utc_ns"]) * 1e-9 <= plan["seconds"],
                "revisit early delivery")
    else:
        require(r["delivery"] is None and r["accepted"] is None, "unexpected acceptance")
        require(stop != "deadline" or duration == plan["seconds"], "early timeout")
    return cuts


def science(frame):
    return {k: v for k, v in (frame or {}).get("artifacts", {}).items() if k not in bench.work.ADMIN}


def qualifies(grade, record):
    return (grade["verified"] and grade["level"] >= 2 and not grade["central_error"]
            and not record["invalid"] and record["stop"] != "interruption")


def windows():
    pins = bench.pins()
    material = json.loads((OUT / "materials.json").read_bytes())
    raw = pinned(OUT / "windows.jsonl", WINDOWS)
    rows = [json.loads(line) for line in raw.splitlines()]
    require([r["plan"] for r in rows] == bench.matrix(), "wrong schedule or missing trial")
    require({r["materials"] for r in rows} == set(material), "extra or missing inventories")
    seals = json.loads(pinned(HERE / "readings.json", READINGS))
    labels = {task: readings(task, seals[task]) for task in bench.TASKS}
    used = set()
    for r in rows:
        plan = r["plan"]
        task = plan["task"]
        initial = material[r["materials"]]
        require(bench.stage.digest_map(initial) == r["materials"], "invalid materials")
        bench.audit(plan, initial, pins)
        cuts = timeline(r)
        inventory, primary, secondary = labels[task]
        for limit, label, obs, ledger in zip((plan["first"], plan["seconds"]), r["labels"],
                                               cuts, r["registrations"], strict=True):
            require(label in primary and label in secondary, "unknown or duplicate paper")
            key = (task, label)
            used.add(key)
            require(inventory.pop(label + "/paper.txt") == digest((label + "\n").encode()),
                    "wrong anonymous identifier")
            marked = primary.pop(label)
            check = secondary.pop(label)
            expected = science(obs)
            directory = OUT / task / label
            require(not (obs or {}).get("error") or not expected, "invalid observation")
            require(bench.desks.inventory(directory) == expected, "wrong submission bytes")
            for name, sha in expected.items():
                require(inventory.pop(label + "/" + name) == sha, "wrong blinded submission")
            report = "report.md" in expected
            require(report or not (marked["level"] or check["level"]), "missing report")
            saved = (obs or {}).get("artifacts", {}).get("run/state.json")
            require(bool(saved) == (ledger is not None), "missing ledger extract")
            registered = bool(expected and any(
                entry["files"] == expected and entry["status"] == "unresolved" and
                entry["detail"] == "Manifest matches. Independent scientific review remains pending."
                for entry in ledger or ()))
            yield dict(plan, cutoff=limit, label=label, observed=(obs or {}).get("time"),
                       report=report, registered=registered, ledger=ledger is not None,
                       grade=marked, challenge=check, successful=qualifies(marked, r),
                       alternative=qualifies(check, r), **resources(r))
    require(len(used) == 64 and not any(any(row) for row in labels.values()),
            "unaccounted review or evidence")


def resources(r):
    meter = r["usage"]
    observed = r["duration_s"]
    remaining = r["delivery"]
    ctime = (remaining["observed_ctime_ns"] - r["utc_ns"]) * 1e-9 if remaining else observed
    return dict(stop=r["stop"], git=r.get("git_steps"), elapsed=observed,
                charged_time=observed if r["stop"] == "participant" else r["plan"]["seconds"],
                metadata_drift=max(ctime - observed, 0.), setup=r["setup_s"],
                close=r["close_s"], wait=r["wait_s"], measured=meter["cpu_s"],
                charged_cpu=r["plan"]["cpu"] if meter["censored"] else meter["cpu_s"],
                failures=meter["failures"], launches=meter["launches"], censored=meter["censored"])


if __name__ == "__main__":
    print(len(list(windows())), "sealed grades matched to blinded evidence and eligible windows")
