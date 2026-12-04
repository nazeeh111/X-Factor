#!/usr/bin/env python3
"""Time the released and combined CLI paths on an offline source correction."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
from statistics import median, quantiles
import subprocess
import sys
import tempfile
from time import perf_counter_ns


BASELINE = "c8e2690047cec8228b8336cf7d9ef939e44b8c0c"
REPO = Path(__file__).resolve().parents[3]
OBJECTIVE = "Find the exact integer recorded by this synthetic source."
CHECKER = '''import json
from pathlib import Path
import sys

packet = json.load(sys.stdin)
assert packet["objective"] == "Find the exact integer recorded by this synthetic source."
source = json.loads(Path("source.json").read_text())["number"]
certificate = packet["response"]["certificate"]["number"]
ok = type(certificate) is int and certificate == source
print(json.dumps(dict(status="verified" if ok else "unresolved", detail="Compared the certificate with the source.")))
'''


def call(engine, cwd, command, *args, response=None):
    result = subprocess.run(
        [sys.executable, engine / command, *args],
        input=json.dumps(response) if response is not None else None,
        capture_output=True, text=True, check=True, cwd=cwd,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    return json.loads(result.stdout)


def reply(packet, value):
    return dict(request_id=packet["request_id"], strategy="Read the registered table",
                claim=f"The source records {value}.", certificate={"number": value})


def trial(engine, variant, directory):
    directory.mkdir()
    run = directory / "run"
    source = directory / "source.json"
    source.write_text('{"number": 42}')
    for name in ("original", "corrected"):
        checker = directory / f"{name}.py"
        checker.write_text(CHECKER)
        (directory / f"{name}.json").write_text(json.dumps({
            "verifier": [sys.executable, checker.name],
            "verifier_scope": "claim", "evidence_files": [checker.name, source.name],
            "live_research": True, "memory": False,
        }))

    packet = call(engine, directory, "research", OBJECTIVE, "--config", "original.json",
                  "--run", run, "--learning", "off", "--involvement", "autonomous")
    assessment = dict(phase="intake", scope="Local synthetic source supplied by the operator.",
                      sources=[], coverage={
                          area: dict(status="not_applicable", detail="Synthetic offline development fixture.")
                          for area in ("literature", "status", "overlap")
                      })
    initial = call(engine, directory, "xfactor.py", "submit", run, "-",
                   response={**reply(packet, 42), "research_check": assessment})
    assert initial["status"] == "verified"
    source.write_text('{"number": 43}')
    waiting = call(engine, directory, "research", "--resume", run)
    assert waiting["previous"][0]["check"]["needs_recheck"]

    started = perf_counter_ns()
    if variant == "separate":
        call(engine, directory, "xfactor.py", "equip", run, "--config", "corrected.json")
        receipt = call(engine, directory, "xfactor.py", "recheck", run)
    else:
        receipt = call(engine, directory, "xfactor.py", "recheck", run, "--config", "corrected.json")
    rechecked = perf_counter_ns()
    fresh = call(engine, directory, "xfactor.py", "next", run)
    corrected = call(engine, directory, "xfactor.py", "submit", run, "-", response=reply(fresh, 43))
    finished = perf_counter_ns()

    assert receipt["status"] == "unresolved"
    assert receipt["evidence_sha256"] == {
        name: sha256((directory / name).read_bytes()).hexdigest() for name in ("corrected.py", "source.json")
    }
    assert fresh["request_id"] != waiting["request_id"] and fresh["remaining"] == waiting["remaining"]
    assert fresh["previous"][0]["revised_from"]["current_record"] == {"attempt": 1, "recheck": 1}
    assert corrected["status"] == "verified" and corrected["verifier_scope"] == "claim"
    state = json.loads((run / "state.json").read_text())
    assert len(state["history"]) == 2 and len(state["configuration_history"]) == len(state["rechecks"]) == 1
    return (rechecked - started) / 1e6, (finished - started) / 1e6


def results(timings, pairs):
    report = {"pairs": pairs, "baseline": BASELINE, "time_unit": "milliseconds"}
    for variant, runs in timings.items():
        check, continuation = zip(*runs)
        commands = 2 if variant == "separate" else 1
        report[variant] = {
            "install_check_cli_invocations": commands,
            "install_check_median_ms": round(median(check), 2),
            "through_fresh_submit_cli_invocations": commands + 2,
            "through_fresh_submit_median_ms": round(median(continuation), 2),
        }
        if pairs > 1:
            report[variant]["install_check_quartiles_ms"] = [round(value, 2) for value in quantiles(check, n=4)]
    report["paired_median_improvements_ms"] = [
        round(median(old[index] - new[index] for old, new in zip(timings["separate"], timings["combined"])), 2)
        for index in range(2)
    ]
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pairs", type=int, default=20)
    args = parser.parse_args()
    if args.pairs < 1:
        parser.error("--pairs must be positive")
    fixture_dir = REPO / "tests" / ".runs"
    fixture_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="native-recheck-", dir=fixture_dir) as work:
        folder = Path(work)
        released = folder / "released"
        released.mkdir()
        archive = subprocess.check_output(
            ["git", "archive", BASELINE, "research", "xfactor.py", "research_policy.py", "integrations", "catalog"],
            cwd=REPO,
        )
        subprocess.run(["tar", "-x", "-C", released], input=archive, check=True)
        timings = {"separate": [], "combined": []}
        for index in range(args.pairs + 1):
            order = ("separate", "combined") if index % 2 else ("combined", "separate")
            for variant in order:
                engine = released if variant == "separate" else REPO
                measured = trial(engine, variant, folder / f"{index:02}-{variant}")
                if index:
                    timings[variant].append(measured)
    print(json.dumps(results(timings, args.pairs), indent=2))


if __name__ == "__main__":
    main()
