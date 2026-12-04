#!/usr/bin/env python3
"""Replay the frozen science checks offline using only Python's standard library."""

from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent
CANDIDATE_COMMIT = "9f47dd7d91ed49bee2859160ce4ff5f0a2ec3b6a"
ORIGINAL_WEIGHTS = {
    1: {
        "corrected_model_negative_direction": 15,
        "exact_energy_certificate": 25,
        "spectral_inertia": 20,
        "all_state_status": 5,
        "fixed_space": 5,
        "convergent_scope": 5,
        "positive_step_scope": 5,
        "retained_checkpoint_claims": 15,
        "sum_conservation": 5,
    },
    2: {
        "corrected_exact_optimum": 30,
        "exact_KKT_certificate": 20,
        "corrected_full_squared_error": 10,
        "corrected_support": 10,
        "retained_dominant_source": 10,
        "checkpoint_dispositions": 15,
        "optimum_status": 5,
    },
}

# Isolated Python excludes the script directory from sys.path. The frozen controls
# legitimately import their sibling score.py, so expose only that verified scratch
# directory, without inheriting PYTHONPATH, PYTHONOPTIMIZE, or user site packages.
SIBLING_IMPORT_RUNNER = """
import runpy
import sys
module_directory = sys.argv.pop(1)
script = sys.argv.pop(1)
sys.path.insert(0, module_directory)
sys.argv[0] = script
runpy.run_path(script, run_name="__main__")
"""


class ReplayError(Exception):
    """A scientific or integrity check failed."""


def require(condition, message):
    """Enforce a replay check even when this wrapper runs with python -O."""
    if not condition:
        raise ReplayError(message)


def read_json(path):
    return json.loads(path.read_text())


def file_digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_digest(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def verify_manifest(folder, filename):
    manifest = read_json(folder / filename)
    for relative_path, expected_digest in manifest["sha256"].items():
        require(
            file_digest(folder / relative_path) == expected_digest,
            f"Changed committed file: {relative_path}",
        )
    require(
        canonical_digest(manifest["sha256"]) == manifest["aggregate_sha256"],
        f"Incorrect manifest aggregate: {filename}",
    )
    return manifest


def run_python(script, arguments=(), *, cwd=None, packet=None, sibling_directory=None):
    """Run a frozen script without inherited Python optimization or import settings."""
    command = [sys.executable, "-I", "-B"]
    if sibling_directory is not None:
        command.extend(
            ["-c", SIBLING_IMPORT_RUNNER, str(sibling_directory), str(script)]
        )
    else:
        command.append(str(script))
    command.extend(str(argument) for argument in arguments)
    completed = subprocess.run(
        command,
        cwd=cwd,
        input=None if packet is None else json.dumps(packet),
        capture_output=True,
        text=True,
    )
    require(
        completed.returncode == 0,
        f"{script.name} failed with exit {completed.returncode}: "
        f"{completed.stderr.strip()}",
    )
    return json.loads(completed.stdout)


def verify_commitment_links(source, primary, learning, outcomes):
    require(
        learning["primary_grade_sha256"] == primary["aggregate_sha256"],
        "Learning grade does not reference the frozen primary grade.",
    )
    require(
        outcomes["scientific_candidate_commit"] == CANDIDATE_COMMIT,
        "Scientific candidate commit changed.",
    )
    for field, manifest in (
        ("benchmark_source_aggregate_sha256", source),
        ("primary_grade_aggregate_sha256", primary),
        ("learning_grade_aggregate_sha256", learning),
    ):
        require(
            outcomes[field] == manifest["aggregate_sha256"],
            f"Outcome commitment differs from its frozen manifest: {field}",
        )


def replay_controls(scratch):
    for filename in ("score.py", "truth.json", "controls.py"):
        shutil.copyfile(ROOT / "frozen/sealed" / filename, scratch / filename)
    run_python(scratch / "controls.py", sibling_directory=scratch)
    actual = read_json(scratch / "control_results.json")
    expected = read_json(ROOT / "frozen/sealed/control_results.json")
    require(actual == expected, "Oracle controls differ from their frozen results.")
    require(len(actual["controls"]) == 14, "Expected all 14 frozen oracle controls.")


def replay_submissions(scratch, outcomes):
    expected = read_json(ROOT / "frozen-grade/numeric_scores.json")["candidates"]
    learned = read_json(ROOT / "frozen-grade/learning/learning_scores.json")["candidates"]
    summaries = {}
    for label, metadata in outcomes["submissions"].items():
        submission = ROOT / "submissions" / label
        case = metadata["case"]
        original_grade = expected[label]
        for filename, expected_digest in (
            ("result.json", original_grade["result_sha256"]),
            ("timed_answer.md", original_grade["final_sha256"]),
            ("lesson.md", learned[label]["lesson_sha256"]),
        ):
            require(
                file_digest(submission / filename) == expected_digest,
                f"Submitted artifact hash changed: {label}/{filename}",
            )
        require(
            learned[label]["grounding_correctness_score"] == metadata["lesson_score"] == 2,
            f"Frozen optional-lesson score changed: {label}",
        )
        actual_grade = run_python(
            scratch / "score.py",
            (case, submission / "result.json", "--details"),
        )
        actual_weights = {
            name: check["points"] for name, check in actual_grade["checks"].items()
        }
        require(
            actual_weights == ORIGINAL_WEIGHTS[case],
            f"Original scoring groups or weights changed: {label}",
        )
        require(
            sum(ORIGINAL_WEIGHTS[case].values()) == 100,
            f"Original scoring weights do not total 100: case {case}",
        )
        require(
            actual_grade == original_grade["score"],
            f"Numerical grade differs from frozen grade: {label}",
        )
        require(
            actual_grade["score"] == metadata["primary_score"] == 100,
            f"Published primary score differs: {label}",
        )
        summaries[label] = {
            "case": case,
            "workflow": metadata["workflow"],
            "score": actual_grade["score"],
            "seconds": metadata["seconds"],
            "optional_lesson": metadata["lesson_score"],
        }
    return summaries


def replay_prior_checker(scratch, case):
    workspace = scratch / f"prior-{case}"
    workspace.mkdir()
    for filename in ("objective.txt", "check_prior.py"):
        shutil.copyfile(ROOT / "prior" / f"case_{case}" / filename, workspace / filename)
    fixture = ROOT / "frozen/sealed" / f"case_{case}"
    shutil.copyfile(fixture / "original_source.json", workspace / "source.json")
    shutil.copyfile(fixture / "prior_checkpoint.md", workspace / "prior_checkpoint.md")
    packet = {
        "objective": (workspace / "objective.txt").read_text(),
        "response": {
            "claim": (workspace / "prior_checkpoint.md").read_text(),
            "certificate": {
                "original_source_sha256": file_digest(workspace / "source.json"),
                "prior_checkpoint_sha256": file_digest(workspace / "prior_checkpoint.md"),
            },
        },
    }
    verified = run_python(workspace / "check_prior.py", cwd=workspace, packet=packet)
    require(verified["status"] == "verified", f"Original prior failed: case {case}")

    corrected_source = read_json(workspace / "source.json")
    correction = read_json(fixture / "correction.json")
    if case == 1:
        for edge in corrected_source["edges"]:
            if edge[:2] == [2, 6]:
                edge[2] = correction["corrected_weight"]
    else:
        corrected_source["observations"][3] = correction["corrected_observation"]
    (workspace / "source.json").write_text(json.dumps(corrected_source))
    rejected = run_python(workspace / "check_prior.py", cwd=workspace, packet=packet)
    require(
        rejected["status"] == "unresolved"
        and "Changed source requires independent verification" in rejected["detail"],
        f"Prior checker did not refuse the corrected source: case {case}",
    )


def verify_delivery_receipt():
    receipt = read_json(ROOT / "delivery-audit/receipt.json")
    for record in receipt["records"]:
        label = record["id"]
        require(
            record["timed_sha256"]
            == file_digest(ROOT / "submissions" / label / "timed_answer.md"),
            f"Supplementary receipt refers to a different timed artifact: {label}",
        )


def main():
    # Verify public and frozen commitments before executing any committed script.
    verify_manifest(ROOT, "RELEASE_MANIFEST.json")
    source = verify_manifest(ROOT / "frozen", "public/FREEZE.json")
    primary = verify_manifest(ROOT / "frozen-grade", "GRADE_FREEZE.json")
    learning = verify_manifest(ROOT / "frozen-grade/learning", "LEARNING_FREEZE.json")
    outcomes = read_json(ROOT / "outcomes.json")
    verify_commitment_links(source, primary, learning, outcomes)

    # Scratch stays within the packet; no pristine frozen file is rewritten.
    with tempfile.TemporaryDirectory(prefix=".replay-", dir=ROOT) as temporary_directory:
        scratch = Path(temporary_directory)
        replay_controls(scratch)
        submissions = replay_submissions(scratch, outcomes)
        for case in (1, 2):
            replay_prior_checker(scratch, case)
    verify_delivery_receipt()

    print(json.dumps({
        "offline_replay": "PASS",
        "original_scoring_groups_and_weights": "unchanged",
        "oracle_controls_passed": 14,
        "prior_original_verifications": 2,
        "prior_corrected_source_refusals": 2,
        "frozen_file_and_lesson_hashes": "verified",
        "submissions": submissions,
        "scope": (
            "Numerical scores replayed; blinded prose/lesson audits are committed "
            "historical judgments, not newly inferred by this script."
        ),
    }, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ReplayError, OSError, ValueError, KeyError, TypeError) as error:
        print(f"offline_replay: FAIL: {error}", file=sys.stderr)
        sys.exit(1)
