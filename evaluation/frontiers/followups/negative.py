"""Try to award credit with the wrong sources, clock, review or submission."""
from copy import deepcopy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from observations import OUT, bench, digest, qualifies, require, timeline, windows


def reject(fn, *args):
    try:
        fn(*args)
    except (KeyError, ValueError):
        return
    raise ValueError("Changed record was accepted")


def main():
    checked = list(windows())
    data = [json.loads(line) for line in (OUT / "windows.jsonl").read_bytes().splitlines()]
    regular = next(r for r in data if r["stop"] == "participant" and r["duration_s"] > 900)
    for key, value in (("accepted", "0"*64), ("duration_s", 2701), ("usage", {}),
                       ("meter", regular["meter"]+"\n"), ("invalid", ["inventory"]),
                       ("endpoints", regular["endpoints"][::-1]), ("state", "open")):
        reject(timeline, dict(deepcopy(regular), **{key:value}))
    for key, value in (("ready", 2701), ("mtime_ns", 0), ("observed_ctime_ns", 0)):
        r = deepcopy(regular)
        r["delivery"][key] = value
        reject(timeline, r)
    altered = deepcopy(regular)
    altered["frames"][-1]["artifacts"]["report.md"] = digest(b"placeholder")
    reject(timeline, altered)
    for stop in [r for r in data if r["usage"]["censored"]]:
        require(stop["stop"] == "interrupted_command", "missing failure")
        reject(timeline, dict(deepcopy(stop), stop="participant"))
        for obs in timeline(stop):
            if obs:
                require(obs["time"] < stop["usage"]["forced_since"], "claimed an interrupted job")
    current = next(r for r in checked if r["arm"] == "current" and r["successful"])
    grade = current["grade"]
    require(qualifies(grade, regular) and not qualifies(grade, dict(regular, stop="interruption")),
            "wrong handling of controller loss")
    for key, val in (("verified", False), ("central_error", True), ("level", 1)):
        require(not qualifies(dict(grade, **{key: val}), regular), "unsafe credit")
    pins = bench.pins()
    initial = json.loads((OUT / "materials.json").read_bytes())
    plan = next(r for r in data if r["plan"]["arm"] == "current" and r["plan"]["task"] == "physics")
    files = initial[plan["materials"]]
    for name in ("answers.json", "run/state.json", "METHOD.md", "support/observations.json",
                 "engine/.agents/skills/x-factor/SKILL.md"):
        reject(bench.audit, plan["plan"], {**files, name:digest(b"leak")}, pins)
    frozen = next(r for r in data if r["plan"]["arm"] == "frozen" and r["plan"]["task"] == "physics")
    reject(bench.audit, frozen["plan"], files, pins)
    print("Rejected evidence, close, clock, review, cutoff, engine and leakage substitutions")


if __name__ == "__main__":
    main()
