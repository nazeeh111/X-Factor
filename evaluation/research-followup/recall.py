"""Replay a fresh native return with scoped diagnostics, irrelevant notes, drift and a strong direct lookup."""

import functools
import hashlib
import json
import math
import re
import subprocess
import sys
import tempfile
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIELD = HERE.parent / "release-field"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(FIELD))
import reference

import xfactor
from integrations.prior_findings import related_findings

RC_OBJECTIVE = "Estimate the discharge time constant from a logged resistor–capacitor transient after a data acquisition restart."
RC_NOTE = "The restarted export labels its time column in milliseconds; the voltage readings are unchanged."
RC_DETAIL = "The residual grows after restart because the time column was read in seconds; convert milliseconds before fitting."
RC_SCOPE = "The logger voltages and resistor–capacitor transient are unchanged."
RC_ORIGINAL = "Measure the resistor–capacitor discharge in a transient."
RC_WRONG = "The time column is already converted; the reversed probe polarity explains the sign."
RC_QUEUE = (
    "In the digital queue simulation restart export, convert the time column from seconds into milliseconds."
)
RC_IRRELEVANT = "The workstation export formatting should use a larger monospace font."
TA_GOAL = "Can the Taillard ta32js incumbent schedule be improved?"
TA_ORIGINAL = "Study the Taillard ta32js scheduling problem."
TA_NOTE = (FIELD / "BULLETIN.md").read_text()
TA_SCOPE = "All incumbent sequencing arcs outside zero-based machines 10 and 11 are retained."
TA_DETAIL = (
    "Dropping the sequencing arcs on machines 10 and 11 leaves a longest path of 1779 in the remaining graph."
)


def original_retrieval():
    if "--frozen" not in sys.argv:
        return related_findings
    data = subprocess.check_output(["git", "show", "b8d010b:integrations/prior_findings.py"], cwd=ROOT)
    if hashlib.sha256(data).hexdigest() != "0faee23e306d98782025b2647e5c87295d2352765caa373c4dadb9f5e5f86ee2":
        raise ValueError("unexpected frozen retrieval source")
    module = types.ModuleType("frozen_prior_findings")
    exec(compile(data, "b8d010b/prior_findings.py", "exec"), module.__dict__)  # noqa: S102 - pinned project source
    return module.related_findings


INPUT_CHECKER = """import json
from pathlib import Path
import sys
packet = json.load(sys.stdin)
data = json.loads(Path("observation.json").read_text())
if packet["response"]["certificate"] == data["expected"]:
    print(json.dumps({"status": "verified", "detail": "Submitted reference value agrees."}))
else:
    print(json.dumps({k:data[k] for k in ("status","detail","assumptions","verified_claim") if k in data}))
"""


def cli(work, *cmd, payload=None):
    result = subprocess.run(
        [sys.executable, "-B", str(ROOT / "xfactor.py"), *map(str, cmd)],
        check=False,
        cwd=work,
        text=True,
        capture_output=True,
        input=None if payload is None else json.dumps(payload),
    )
    if result.returncode:
        raise ValueError(result.stderr)
    return json.loads(result.stdout)


def add_peer(project, key, goal, detail, scope, value, status="unresolved", private=False):
    work = project / "sources" / key
    work.mkdir(parents=True)
    evidence = work / "observation.json"
    evidence.write_text(
        json.dumps({"detail": detail, "assumptions": [scope], "expected": value, "status": status})
    )
    (work / "verify.py").write_text(INPUT_CHECKER)
    conf = work / "config.json"
    conf.write_text(
        json.dumps(
            {"evidence_files": ["verify.py", evidence.name], "verifier": [sys.executable, "verify.py"]}
        )
    )
    run = project / "research-runs" / key
    cli(
        project,
        "start",
        goal,
        "--config",
        conf,
        "--run",
        run,
        "--knowledge",
        "isolated" if private else "project",
        "--knowledge-root",
        project,
    )
    request = cli(project, "next", run)
    check = cli(
        project,
        "submit",
        run,
        "-",
        payload={
            "strategy": "Test the proposed reading",
            "claim": "Unchecked model text",
            "sources": [],
            "certificate": "incorrect",
            "next_action": "Inspect the measured discrepancy",
            "request_id": request["request_id"],
        },
    )
    if check["status"] != status:
        raise ValueError("failed to establish source receipt")
    return run, evidence


def native_return(project, name, goal, note):
    run = project / "research-runs" / name
    cli(project, "start", goal, "--run", run, "--knowledge", "project", "--knowledge-root", project)
    initial = cli(project, "next", run)
    cli(project, "context", run, note)
    packet = cli(project, "next", run)
    if (
        initial["request_id"] == packet["request_id"]
        or packet["objective"] != goal
        or len(packet["related"]) > 3
    ):
        raise ValueError("native return changed the objective or failed to refresh")
    state = json.loads((run / "state.json").read_text())
    peers = list(xfactor.peer_records(run, state))
    receipt = functools.partial(xfactor.attempt_receipt, snapshots={})
    retrieval = original_retrieval()
    baseline = retrieval(peers, goal, xfactor.related_claim_checks, receipt)
    concatenated = retrieval(peers, goal + "\n" + note, xfactor.related_claim_checks, receipt)
    return {
        "original": baseline,
        "concatenated": concatenated,
        "scoped": packet["related"],
        "direct": direct(peers, goal, note, receipt),
    }


def direct(peers, goal, note, receipt):
    # A direct researcher can independently intersect the subject with the source goal,
    # search verifier wording for new details, and inspect the up-to-date receipt.
    def words(text):
        noncontent = {
            "the",
            "a",
            "an",
            "to",
            "from",
            "is",
            "in",
            "and",
            "for",
            "of",
            "on",
            "at",
            "its",
            "after",
            "are",
            "can",
            "be",
            "study",
        }
        return set(re.findall(r"[^\W_]+", text.casefold())) - noncontent

    goal_words = words(goal)
    new_words = words(note) - goal_words
    found = []
    for path, peer in peers:
        for i, item in enumerate(peer["history"], 1):
            check = item["check"]
            if check["status"] != "unresolved" or item["response"].get("certificate") is None:
                continue
            current = receipt(peer, i)
            subject = words(peer["objective"]) - words(check["detail"])
            matches = new_words & words(check["detail"])
            if current["evidence_status"] != "current" or current["effective_check"] != check:
                continue
            if not (subject & goal_words) or len(matches) < 2:
                continue
            found.append(
                (
                    (len(matches), len(subject & goal_words), i, str(path)),
                    {
                        "attempt": i,
                        "record": str(path),
                        "request_id": current["request_id"],
                        "evidence": {"assumptions": check["assumptions"], "status": "unresolved"},
                        "prior_claim": check["detail"],
                        "kind": "candidate_diagnostic",
                    },
                )
            )
    return [max(found, key=lambda row: row[0])[1]] if found else []


def grade(leads, target, scope, expected, decoys):
    diagnostics = [r for r in leads if r.get("kind") == "candidate_diagnostic"]
    selected = [r for r in diagnostics if Path(r["record"]).parent == target]
    ok = False
    if selected:
        lead = selected[0]
        request_id = json.loads((target / "state.json").read_text())["history"][0]["response"]["request_id"]
        ok = (
            lead["request_id"] == request_id
            and lead["attempt"] == 1
            and lead["evidence"].get("assumptions") == [scope]
            and lead["evidence"]["status"] == "unresolved"
        )
    wrong = [Path(r["record"]).parent.name for r in diagnostics if Path(r["record"]).parent.name in decoys]
    if not expected:
        # A normal question match may still be present when only the latest note is
        # irrelevant. Grade erroneous nominations on those cases separately below.
        return {
            "target_available": ok,
            "wrong_domain_or_candidate": wrong,
            "context_nominated": [Path(r["record"]).parent.name for r in diagnostics if "context_note" in r],
        }
    return {"target_available": ok, "wrong_domain_or_candidate": wrong}


def run(project, family):
    project.mkdir()
    if family == "rc":
        goal, note, original, detail, scope = RC_OBJECTIVE, RC_NOTE, RC_ORIGINAL, RC_DETAIL, RC_SCOPE
        # The fixture includes a curve halving from 8 to 4 volts over 1000 milliseconds.
        value = (1000 / 1000) / math.log(8 / 4)
        wrong_goal, wrong_detail = RC_ORIGINAL, RC_WRONG
        foreign_goal, foreign_detail = "Validate timestamps in a digital queue simulation.", RC_QUEUE
        unrelated = RC_IRRELEVANT
    else:
        goal, note, original, detail, scope = TA_GOAL, TA_NOTE, TA_ORIGINAL, TA_DETAIL, TA_SCOPE
        value = reference.retained({10, 11})
        if value != 1779:
            raise ValueError("field reconstruction changed")
        wrong_goal, wrong_detail = TA_ORIGINAL, "An overlap remains on an occupied machine."
        foreign_goal, foreign_detail = (
            "Classify sequencing reads in an assembly graph.",
            "After dropping sequencing arcs the remaining graph still forces a path through both pairs.",
        )
        unrelated = "Set the document headings in a bigger font."
    target, evidence = add_peer(project, "applicable", original, detail, scope, value)
    add_peer(project, "different-issue", wrong_goal, wrong_detail, "Other reading", 0)
    add_peer(project, "different-domain", foreign_goal, foreign_detail, "Different process", 0)
    add_peer(project, "private", original, detail + " " + note, "Private", value, private=True)
    if family == "rc":
        add_peer(
            project,
            "layout",
            "Study workstation export formatting.",
            "The workstation export formatting requires a larger monospace font.",
            "Typesetting",
            0,
        )
    # A private practice artifact can contain the exact vocabulary. It is outside
    # every retrieval arm's scientific source set, including the direct reader.
    private_study = target / ".learner-practice"
    private_study.mkdir(mode=0o700)
    (private_study / "state.json").write_text(
        json.dumps({"private_learner_answer": "NEVER-RETRIEVE " + note})
    )
    # Competing same-subject records are eligible under every arm and carry the first
    # two places. Retaining them detects crowding by an overly broad note query.
    for i in range(3):
        add_peer(
            project,
            f"general-{i}",
            goal,
            f"{goal} Stage {i} passed an instrument check.",
            f"Stage {i}",
            i,
            status="partial",
        )
    results = {}
    decoys = {"different-issue", "different-domain", "private", "layout"}

    def compare(label, objective, n, expected=True):
        arms = native_return(project, label, objective, n)
        results[label] = {
            method: grade(leads, target, scope, expected, decoys) for method, leads in arms.items()
        }
        if "NEVER-RETRIEVE" in json.dumps(arms) or any(
            Path(r["record"]).parent.name == "private" for leads in arms.values() for r in leads
        ):
            raise ValueError("an excluded source entered a retrieval arm")

    if family == "ta32":
        compare("actual-field-wording", (FIELD / "common/BRIEF.md").read_text(), note)
    compare("relevant", goal, note)
    compare("unrelated", goal, unrelated, False)
    evidence.write_text(evidence.read_text() + "\n")
    compare("changed-input", goal, note, False)
    # Establish a supported revision and withdraw it under a fresh registered check.
    source = json.loads(evidence.read_text())
    evidence.write_text(json.dumps(dict(source, status="partial", verified_claim=detail)))
    cli(project, "recheck", target, "--attempt", "1")
    evidence.write_text(json.dumps(dict(source, detail="Recheck superseded this observation. " + detail)))
    cli(project, "recheck", target, "--attempt", "1")
    compare("withdrawn", goal, note, False)
    return results


def main():
    scratch = ROOT / ".validation"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch, ignore_cleanup_errors=True) as tmp:
        results = {family: run(Path(tmp) / family, family) for family in ["ta32", "rc"]}
    if "--write" in sys.argv:
        (HERE / "recall-results.json").write_text(json.dumps(results, indent=2) + "\n")
    elif results != json.loads((HERE / "recall-results.json").read_text()):
        raise ValueError("diagnostic retrieval outcomes changed")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
