"""Reconcile the frozen leaderboard with the corollary discovered after the trials."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from integrations.attribution import bounds, compare
from prior_bound import upper_edges

sys.path.insert(0, str(HERE.parent))
import replay

SCOPE = "Unrestricted induced path in the binary 9-cube, length in edges"


def metric(value):
    return dict(name="upper bound", scope=SCOPE, direction="min", value=value)


def reviewed_trials(cases):
    # Use the actual submission files, auditor findings and times. Prefix enumeration
    # is a separate endpoint exercised by the full discovery-and-transfer replay.
    replay.freeze_inputs()
    expected = {(block, arm) for block in (1, 2) for arm in ("direct", "xfactor", "autoresearch")}
    if len(cases) != len(expected) or {(c["block"], c["arm"]) for c in cases} != expected:
        raise ValueError("Expected both blocks of all three investigators")
    with tempfile.TemporaryDirectory(prefix="xf-credit-") as directory:
        folder = replay.unpack_evidence(HERE.parent, Path(directory))
        omissions = replay.read_json(folder / "bytecode-omissions.json")
        seen = set()
        for run in cases:
            files, record = replay.receipt(run, 300, seen, folder, omissions)
            grades = {digest: {} for digest in files}
            replay.review_proofs(run, files, record, grades, folder)
            supported = [grade["global_upper"]["upper_edges"] for grade in grades.values()
                         if grade.get("global_upper", {}).get("status") == "verified"]
            score = run["score"]["global_upper"]
            if not supported or type(score) is not int or min(supported) != score:
                raise ValueError("The score lacks a matching reviewed global proof")
            yield run, score


def audit():
    base = HERE.parent
    inputs = json.loads((base / "inputs.json").read_bytes())
    brief_path = "discovery/packet/BRIEF.md"
    brief = (base / brief_path).read_bytes()
    if sha256(brief).hexdigest() != inputs[brief_path] or b"[191,255]" not in brief:
        raise ValueError("The published starting interval belongs to a different trial.")
    supplied = 255
    implied = upper_edges()
    sources = ["https://arxiv.org/html/2609.27483v1#S5", "https://arxiv.org/html/2607.15270v3#A4.SS1"]
    priors = bounds([
        dict(source=1, locator="Section 5", derivation="Huang applied to all 512 vertices.",
             assumptions=[], metric=metric(supplied)),
        dict(source=2, locator="Appendix D.1–D.2 and Eq. 7",
             derivation="Assume the published 7-face table. See literature-bound.md and prior_bound.py.",
             assumptions=[], metric=metric(implied))
    ], sources)
    rows = []
    for run, score in reviewed_trials(replay.read_json(base / "results.json")["discovery"]):
        finding = dict(status="partial", verified_claim=f"At most {score} edges.",
                       progress_metric=metric(score), evidence_sha256={run["receipt"]: run["sha256"]})
        prospective = compare(finding, priors[:1])
        corrected = compare(finding, priors)
        rows.append(dict(block=run["block"], arm=run["arm"], edges=score,
                         gain_vs_brief=int(prospective["signed_gain"]), gain_vs_implication=int(corrected["signed_gain"]),
                         relation=corrected["relation"]))
    return dict(supplied=supplied, literature_implied=implied, sources=sources, timed=rows,
                review=dict(phase="post_run", bound=implied, investigator_credit=0,
                            condition="The archived review assumed the published seven-face table"))


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
