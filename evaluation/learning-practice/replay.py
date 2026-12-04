"""Replay the signed-pulse practice interaction through the production CLIs."""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
from pulse_checker import OBJECTIVE, fixture, replay

FOLDER = Path(__file__).resolve().parent
ROOT = FOLDER.parents[1]
MISCONCEPTION = "If the pulse values and exact totals are the same, reordering them cannot affect the stored count."
REPAIR_ANSWER = (
    "The exact total is 72057594037927939. It is three counts from 72057594037927936 and thirteen from "
    "the next binary64 value, so the stored count stays 72057594037927936."
)
TRANSFER_ANSWER = (
    "North stores **−1**, South stores **2**, and the exact count is **2**. North starts at 3. When it adds M, "
    "the exact sum M+3 is 3 away from M and 5 away from M+8, so it rounds to M. Subtracting M then gives 0. "
    "The last two pulses take it to −2 and then −1. South adds and subtracts M first, returning to 0 exactly. "
    "Its remaining pulses take it to −2, then −1, then 2. In exact arithmetic the two large pulses cancel in "
    "either order, leaving 3−2+1=2."
)
CONCEPT = "Pulse order and stepwise binary64 rounding"
TRANSFER_QUESTION = (
    "Two data loggers start at 0 and add signed pulse counts one at a time using ordinary binary64. "
    "Let M = 2^55 = 36028797018963968. The smallest binary64 value above M is M + 8. "
    "Every addition rounds to the nearest representable value, with ties to even. All the input counts "
    "are exactly representable. Logger North receives [+3, +M, -M, -2, +1]. Logger South receives "
    "[+M, -M, -2, +1, +3]. What number does each logger store at the end, what should the exact count be, "
    "and how do you account for your results?"
)
EXPORTS = {
    "manuscript": ("integrations/manuscript.py",),
    "report": ("xfactor.py", "report"),
    "review": ("integrations/passes.py", "review"),
    "learn": ("integrations/passes.py", "learn"),
    "lesson": ("integrations/passes.py", "lesson"),
}
FROZEN_METRICS = {
    "A": ((4, 3.25, 12), (8, 0, 0), (0, 4, 4)),
    "B": ((4, 2.75, 12), (6, .25, 1), (0, 2, 6)),
}


def cli(program, *args, payload=None, error=None):
    process = subprocess.run(
        [sys.executable, str(ROOT / program), *map(str, args)],
        input=json.dumps(payload).encode("utf-8") if payload is not None else b"",
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=ROOT,
        env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1"),
        timeout=30,
    )
    if error is not None:
        assert process.returncode and error in process.stderr.decode("utf-8"), (program, args)
    elif process.returncode:
        raise RuntimeError(f"{program} {args[0]} failed: {process.stderr.decode('utf-8')}")
    return process.stdout


def enter(run, action=None, packet=None, *, error=None, **fields):
    command = ["practice", run]
    if action:
        command.append(action)
    payload = None
    if packet is not None:
        command.append("-")
        payload = dict(question_id=packet["question_id"], **fields)
    output = cli("integrations/passes.py", *command, payload=payload, error=error)
    return json.loads(output) if error is None else None


def frozen_certificate(release):
    ordinary, compensated, paired = FROZEN_METRICS[release]
    metrics = {}
    for name, (exact, mean, maximum) in zip(("ordinary", "compensated"), (ordinary, compensated)):
        metrics[name] = dict(exact=exact, total=8, mean_absolute_error_counts=mean, max_absolute_error_counts=maximum)
    return {"release": release, "metrics": metrics, "paired_comparison": dict(zip(
        ("ordinary_better", "compensated_better", "ties"), paired))}


def bootstrap(work):
    run = work / "run"
    objective, evidence, config = (work / name for name in ("objective.txt", "data.json", "config.json"))
    objective.write_text(OBJECTIVE, encoding="utf-8")
    shutil.copyfile(FOLDER / "pulse_checker.py", work / "pulse_checker.py")
    config.write_text(json.dumps(dict(
        verifier=[sys.executable, "pulse_checker.py"],
        evidence_files=["pulse_checker.py", "data.json", "objective.txt"], memory=False,
    )), encoding="utf-8")
    evidence.write_text(json.dumps(fixture("A")), encoding="utf-8")
    cli("xfactor.py", "start", "--run", run, "--config", config, "--goal-file", objective, "--learning", "off")
    verified = []
    for release in ("A", "B"):
        if release == "B":
            evidence.write_text(json.dumps(fixture(release)), encoding="utf-8")
            stale = json.loads(cli("xfactor.py", "recheck", run))
            assert stale["status"] == "unresolved"
        pending = json.loads(cli("xfactor.py", "next", run))
        result = json.loads(cli("xfactor.py", "submit", run, "-", payload=dict(
            request_id=pending["request_id"], strategy="Compare the registered traces against exact integer addition.",
            claim=f"Replay release {release} under the registered rounding rules.", certificate=frozen_certificate(release),
        )))
        assert result["status"] == "verified"
        verified.append(release)
    return run, evidence, verified


def current_exports(run, work, suffix):
    exports = {name: cli(*command, run) for name, command in EXPORTS.items()}
    output_path = work / f"notebook-{suffix}.html"
    cli("integrations/notebook.py", run, "--output", output_path)
    exports["notebook"], matches = re.subn(
        rb'Exported <time datetime="[^"]+">[^<]+</time>',
        b"Exported <time></time>", output_path.read_bytes(),
    )
    assert matches == 1
    return exports


def fingerprint(content):
    return hashlib.sha256(content).hexdigest()


def assess(run, work, stage, question, answer, intuition, rubric, baseline, *, test_drift=None):
    public = enter(run, "--exercise", stage, concept=CONCEPT, intuition=intuition, question=question, rubric=rubric)
    assert public == enter(run)
    assert set(public) == {"audience", "stage", "status", "question_id", "intuition", "question"}
    assert public["intuition"] == intuition and public["status"] == "question"
    assessment = enter(run, "--answer", public, response=answer, uncertain=False)
    assert assessment == enter(run, "--handoff")
    assert assessment["status"] == "assess" and assessment["learner"]["response"] == answer
    assert assessment["exercise"]["rubric"] == rubric
    assert enter(run) == dict(audience="learner", stage=stage["stage"], status="awaiting_feedback")
    private = run / ".learner-practice"
    session_path = private / "session.json"
    session = session_path.read_bytes()
    assert stat.S_IMODE(private.stat().st_mode) == 0o700
    assert stat.S_IMODE(session_path.stat().st_mode) == 0o600
    assert json.loads(session)["answer"]["response"] == answer

    if test_drift is not None:
        original = test_drift.read_bytes()
        try:
            test_drift.write_bytes(original + b"\n")
            enter(run, "--handoff", error="needs rechecking")
            enter(run, "--feedback", assessment, error="needs rechecking",
                  decision="repair", feedback="Unused while evidence differs.", focus=CONCEPT)
            assert session_path.read_bytes() == session
        finally:
            test_drift.write_bytes(original)

    outputs = current_exports(run, work, stage["stage"])
    assert baseline == outputs, [name for name in outputs if baseline[name] != outputs[name]]
    assert all(answer.encode("utf-8") not in output and rubric.encode("utf-8") not in output
               and b".learner-practice" not in output for output in outputs.values())
    return assessment


def feedback(run, packet, decision, details, focus, next_stage):
    result = enter(run, "--feedback", packet, decision=decision, feedback=details, focus=focus)
    assert result["status"] == "feedback" and result["next_stage"] == next_stage
    draft = enter(run, "--continue")
    assert draft["stage"] == next_stage
    session = json.loads((run / ".learner-practice/session.json").read_bytes())
    assert session["answer"] is None and session["exercise"] is None
    return draft


def check_arithmetic():
    release = fixture("B")["input_traces"]
    first, control = (replay(release[name]) for name in ("S01", "C01"))
    assert (first["reference"], first["ordinary"], first["compensated"]) == (2, 1, 1)
    assert (control["reference"], control["ordinary"], control["compensated"]) == (2, 2, 2)
    repair = replay([2**56, 3])
    assert (repair["reference"], repair["ordinary"]) == (2**56 + 3, 2**56)
    magnitude = 2**55
    north, south = replay([3, magnitude, -magnitude, -2, 1]), replay([magnitude, -magnitude, -2, 1, 3])
    assert (north["reference"], north["ordinary"]) == (2, -1)
    assert (south["reference"], south["ordinary"]) == (2, 2)
    assert [step["ordinary"] for step in north["steps"]] == [3, magnitude, 0, -2, -1]
    assert [step["ordinary"] for step in south["steps"]] == [magnitude, 0, -2, -1, 2]
    return {"S01": first, "C01": control, "repair": repair, "North": north, "South": south}


def study(work):
    run, evidence, releases = bootstrap(work)
    primary = run / "state.json"
    registered = {name: (work / name).read_bytes() for name in ("pulse_checker.py", "data.json", "objective.txt")}
    before = primary.read_bytes()
    baseline = current_exports(run, work, "baseline")
    manuscript = json.loads(baseline["manuscript"])["primary"]
    assert manuscript["certificate"] == frozen_certificate("B")
    assert manuscript["evidence_status"] == "current"
    assert (manuscript["role"], manuscript["scope"]) == ("primary", "checker_statement")
    assert manuscript["evidence_sha256"] == {name: fingerprint(data) for name, data in registered.items()}

    assert enter(run) == dict(audience="learner", status="inactive")
    assert not (run / ".learner-practice").exists()
    results = check_arithmetic()
    initial = enter(run, "--start-local")
    assert initial["evidence"]["certificate"] == frozen_certificate("B")
    assert initial["evidence"]["record"] == "state.json#/history/1"
    packet = assess(
        run, work, initial,
        ("In corrected release B, S01 receives [+1, +M, -M, +1] and C01 receives [+M, -M, +1, +1], "
         "where M = 2^54. Both registers start at zero and the next representable value above M is M + 4. "
         "What is each trace's exact total and ordinary binary64 stored count? Explain your reasoning."),
        MISCONCEPTION, "An exact integer reference and a device register track the same signed pulses.",
        "Both exact references are 2. S01 stores 1 and C01 stores 2 because S01 rounds the first M + 1 to M.",
        baseline, test_drift=evidence,
    )
    repair = feedback(run, packet, "repair",
                      "Both exact totals are 2. The checker gives S01 a stored count of 1 and C01 a stored count of 2. "
                      "S01 loses the first unit when M + 1 rounds to M before the large pulses cancel.",
                      "Compare one exact sum to its neighboring binary64 values.", "repair")
    packet = assess(
        run, work, repair,
        ("A register holds 2^56 = 72057594037927936. The next binary64 value above it is 16 counts higher. "
         "A +3 pulse arrives. What is the exact total, which value does the register store, and why?"),
        REPAIR_ANSWER, "Look at one addition.",
        "The exact total is 2^56 + 3. The distances are 3 and 13, so binary64 stores 2^56.", baseline,
    )
    transfer = feedback(run, packet, "ready",
                        "You compared the correct distances. The register stays at its old value while the exact total increases.",
                        CONCEPT, "transfer")
    packet = assess(
        run, work, transfer, TRANSFER_QUESTION, TRANSFER_ANSWER, "",
        "North stores −1, South stores 2, and both exact totals are 2. North rounds M + 3 to M before cancellation.",
        baseline,
    )
    complete = feedback(run, packet, "ready",
                        "Your stored counts and exact totals match the independent replays. Your M + 3 step locates the error.",
                        CONCEPT, "complete")
    assert complete == enter(run) == dict(audience="learner", stage="complete", status="complete")
    assert primary.read_bytes() == before
    assert all((work / name).read_bytes() == data for name, data in registered.items())
    assert current_exports(run, work, "complete") == baseline
    assert enter(run, "--forget") == dict(audience="learner", status="inactive")
    assert not (run / ".learner-practice/session.json").exists()
    return {
        "verified_releases": releases, "stale_release_A_certificate_rejected_on_B": True,
        "branch": [initial["stage"], repair["stage"], transfer["stage"], complete["stage"]],
        "checked_arithmetic": results,
        "private_storage": {"directory": "0700", "session": "0600", "responses_cleared_on_advance": True},
        "registered_evidence_drift_blocked_handoff_and_feedback": True,
        "state_sha256": fingerprint(before),
        "identical_exports_sha256": {name: fingerprint(data) for name, data in baseline.items()},
        "normalized_export_field": "notebook export timestamp",
    }


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run the replay with Python assertions enabled.")
    with TemporaryDirectory(prefix="xf-learning-practice-") as scratch:
        print(json.dumps(study(Path(scratch)), indent=2))
