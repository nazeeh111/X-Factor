"""Replay public scientific evidence and an optional, separately authored engine check."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "work"
TRACE = ROOT / "trace"
OBJECTIVE = "Mpemba effect in Markovian relaxation"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def command(script, *args, reply=None):
    result = subprocess.run(
        [sys.executable, str(script), *map(str, args)],
        input=json.dumps(reply) if reply is not None else None,
        text=True,
        capture_output=True,
        check=True,
    )
    return json.loads(result.stdout)


def compare(actual, expected, description):
    if actual != expected:
        raise ValueError(f"{description} differs from the recorded result.")


def physics():
    checkpoint = read(TRACE / "checkpoints.json")
    hashes = {
        name: hashlib.sha256((WORK / name).read_bytes()).hexdigest()
        for name in checkpoint["input_sha256"]
    }
    compare(hashes, checkpoint["input_sha256"], "Scientific input hashes")
    exact = command(WORK / "checker.py")
    compare(exact, read(WORK / "exact-result.json"), "Exact calculation")
    compare(command(WORK / "checker.py", "--controls"), read(WORK / "control-results.json"),
            "False and weaker controls")
    for precision, name in [(60, "lu-raz-result.json"), (90, "lu-raz-result-90.json")]:
        data = command(WORK / "replicate_lu_raz.py", "--precision", precision)
        compare(data, read(WORK / name), f"{precision}-digit reproduction")
        if precision == 60:
            compare(data, read(TRACE / "numerical-benchmark.json"), "Numerical checkpoint")
        suffix = "" if precision == 60 else "-90"
        turning = command(WORK / "turning_point_lu_raz.py", "--precision", precision)
        compare(turning, read(WORK / f"lu-raz-turning-point{suffix}.json"),
                f"{precision}-digit turning point")
    verification = read(TRACE / "exact-check.json")
    compare({key: verification[key] for key in exact}, exact, "Exact checker checkpoint")
    registered = {name: hashes[name] for name in verification["evidence_sha256"]}
    compare(registered, verification["evidence_sha256"], "Registered evidence hashes")
    manuscript = read(ROOT / "manuscript-handoff.json")["primary"]
    compare(manuscript["role"], "primary", "Evidence summary role")
    compare(manuscript["scope"], "checker_statement", "Evidence summary scope")
    compare(manuscript["statement"], exact["verified_claim"], "Evidence summary statement")
    compare(manuscript["evidence_sha256"], registered, "Evidence summary hashes")


def engine_replay(engine, run):
    """Exercise the contract with small authored fixtures, not saved host responses."""
    cli = engine / "xfactor.py"
    packet = command(
        engine / "research", "--native", "--learning", "off", "--steps", 5,
        "--run", run, OBJECTIVE,
    )

    def submit(strategy, claim, **fields):
        return command(cli, "submit", run, "-", reply={
            "request_id": packet["request_id"], "strategy": strategy,
            "claim": claim, "sources": [], **fields,
        })

    # This offline assessment records replay scope; it makes no live-search assertion.
    intake = submit(
        "Exercise an offline public scientific fixture.", "No literature search is repeated.",
        certificate={},
        brief={"statement": "Check one rational witness and a separate numerical benchmark.",
               "prior_status": "Established mechanism; no novelty assessment in this replay.",
               "as_of": "2026-12-03", "assumptions": [], "sources": [],
               "success_criteria": ["Replay the exact checker.", "Replay the numerical fixture."]},
        research_check={"phase": "intake", "scope": "Offline public fixture replay only.",
                        "coverage": {area: {"status": "not_applicable",
                                           "detail": "This replay performs no live literature check."}
                                     for area in ("literature", "status", "overlap")},
                        "sources": []},
    )
    compare(intake.get("research_checkpoint"), True, "Offline intake checkpoint")
    command(cli, "equip", run, "--config", WORK / "config.json")
    packet = command(cli, "next", run)
    observed = submit(
        "Replay the public published-parameter calculation.", "Separate numerical benchmark.",
        certificate={}, tool_call={"name": "replicate_lu_raz", "input": {}},
    )
    compare(observed["observation"], read(TRACE / "numerical-benchmark.json"), "Engine numerical observation")
    packet = command(cli, "next", run)
    checked = submit(
        "Replay the exact rational certificate.", read(TRACE / "exact-check.json")["verified_claim"],
        certificate={"case": "exact_witness.json"},
    )
    expected = dict(read(TRACE / "exact-check.json"), verifier_scope="claim")
    compare(checked, expected, "Verified rational witness and scope")
    status = command(cli, "status", run)
    compare(status["status"], "active", "Broader investigation remains open")
    compare(status["completed"], 3, "Authored fixture checkpoint count")
    resumed = command(engine / "research", "--resume", run)
    compare(resumed["objective"], OBJECTIVE, "Original objective on resume")
    compare(resumed["remaining"], 2, "Remaining research budget")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", type=Path, help="X Factor checkout for a separately authored contract replay")
    parser.add_argument("--run", type=Path, help="New output path for the optional engine check")
    args = parser.parse_args()
    if bool(args.engine) != bool(args.run):
        parser.error("--engine and --run must be supplied together")
    physics()
    print("Exact result, three controls, dual-precision source benchmark and turning point, and evidence hashes match.")
    if args.engine:
        engine_replay(args.engine.resolve(), args.run.resolve())
        print("The engine verified the rational witness and resumed the broader investigation with two rounds left.")


if __name__ == "__main__":
    main()
