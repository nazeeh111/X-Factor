"""Verify the precommitment, recompute the two optima and grade every sealed answer."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "assessment"))
from controls import controls
from oracle import calibration_truth, load
from score import references, score


def read(path):
    return json.loads(path.read_text())


def verify(path, wanted):
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != wanted:
        raise ValueError(f"Digest mismatch: {path.relative_to(BASE)}")


def grade():
    anchors = read(BASE / "commitments.json")
    verify(BASE / "precommit.json", anchors["protocol_and_input_commitment"])
    verify(BASE / "runtimes" / "candidate-freeze.json", anchors["candidate_manifest"])
    freeze = read(BASE / "runtimes" / "candidate-freeze.json")
    archived = read(BASE.parent / "historical-runtimes.json")
    if archived["sha256"]["release-study/runtimes/candidate-delta.zip"] != freeze["delta_sha256"]:
        raise ValueError("Archived runtime reference differs from the frozen manifest")
    commitment = read(BASE / "precommit.json")
    for name, wanted in commitment["sha256"].items():
        verify(BASE / name, wanted)
    prior = calibration_truth(load("prior-data.json"))
    previous = load("prior-receipt.json")
    assert all(prior[k] == previous[k] for k in prior), (
        "Prior endpoint receipt is incorrect"
    )
    checks = controls()
    _, best, _, truth = refs = references()
    referee_dir = BASE / "assessment" / "referee"
    observed_reference = json.loads(
        subprocess.check_output(
            [
                sys.executable,
                "-B",
                "-S",
                str(referee_dir / "independent.py"),
                str(BASE / "common"),
            ],
            text=True,
        )
    )
    if observed_reference != read(referee_dir / "reference.json"):
        raise ValueError("Independent referee output changed")
    if score(observed_reference, *refs)["correct_components"] != 10:
        raise ValueError("Independent referee disagrees with the original oracle")

    rows = {}
    for folder in sorted((BASE / "records").glob("*")):
        clock = read(folder / "start.json")
        if clock["limit"] != 240:
            raise ValueError("Unmatched marked allowance")
        observations = []
        first_complete = None
        for path in sorted(
            folder.glob("[0-9]*/receipt.json"), key=lambda f: int(f.parent.name)
        ):
            receipt = read(path)
            omissions_path = path.parent / "omissions.json"
            omissions = read(omissions_path) if omissions_path.exists() else {}
            for name, wanted in receipt["sha256"].items():
                if name in omissions:
                    if (
                        name in ("answer.json", "report.md")
                        or omissions[name]["sha256"] != wanted
                    ):
                        raise ValueError("Incorrect omission")
                else:
                    verify(path.parent / name, wanted)
            elapsed = receipt["elapsed"]
            if not 0 <= elapsed <= clock["limit"] or (
                observations and elapsed <= observations[-1]["elapsed"]
            ):
                raise ValueError("Bad receipt chronology")
            fields = score(read(path.parent / "answer.json"), *refs)
            if fields["correct_components"] == 10 and first_complete is None:
                first_complete = elapsed
            sources = sorted(
                x
                for x in receipt["sha256"]
                if x not in ("answer.json", "report.md") and x not in omissions
            )
            observations.append(
                dict(
                    fields,
                    elapsed=elapsed,
                    sources=sources,
                    report="report.md" in receipt["sha256"],
                )
            )
        workflow = folder / "workflow.json"
        record = read(workflow) if workflow.exists() else None
        if record:
            verify(
                BASE / "runtimes" / (record["revision"] + ".json"),
                record["runtime_manifest_sha256"],
            )
        last = observations[-1] if observations else score({}, *refs)
        rows[folder.name] = {
            "seals": len(observations),
            "first_full_seconds": first_complete,
            "final": last,
            "all_seals": observations,
            "workflow": record,
        }
    return {
        "survey_oracle": best,
        "calibration_oracle": truth,
        "oracle_controls": checks,
        "arms": rows,
    }


def replay_solvers(arms):
    """Run the reviewed authors' enumerators on fresh copies of the common inputs."""
    work = BASE / ".work"
    work.mkdir(exist_ok=True)
    for label, result in arms.items():
        sealed = BASE / "records" / label / str(result["seals"])
        with tempfile.TemporaryDirectory(
            dir=work, ignore_cleanup_errors=True
        ) as folder:
            desk = Path(folder)
            for source in (BASE / "common").glob("*.json"):
                shutil.copyfile(source, desk / source.name)
            program = next(
                source
                for source in (sealed / "solver.py", sealed / "solve.py")
                if source.exists()
            )
            shutil.copyfile(program, desk / program.name)
            call = subprocess.run(
                [sys.executable, "-B", "-S", program.name],
                cwd=desk,
                capture_output=True,
                text=True,
                check=True,
                timeout=120,
            )
            written = desk / "answer.json"
            observed = read(written) if written.exists() else json.loads(call.stdout)
            if observed != read(sealed / "answer.json"):
                raise ValueError(f"{label} source returned a different answer")
            print(f"{label} enumerator reproduced its exact submitted answer.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--record",
        action="store_true",
        help="Write results.json after initial collection",
    )
    p.add_argument(
        "--solvers",
        action="store_true",
        help="Also run the archived investigator enumerators on fresh inputs",
    )
    args = p.parse_args()
    result = grade()
    path = BASE / "results.json"
    if args.record:
        path.write_text(json.dumps(result, indent=2) + "\n")
    elif path.exists() and read(path) != result:
        raise SystemExit("Recomputed scores differ from the published result.")
    print(
        f"Matched {len(result['arms'])} arms. Survey maximum {result['survey_oracle']['optimum']}; "
        f"calibration count {result['calibration_oracle']['count']}."
    )
    for label, item in result["arms"].items():
        print(
            label,
            item["final"]["array_verified_value"],
            sum(item["final"]["calibration_components"]),
            item["first_full_seconds"],
        )

    if args.solvers:
        replay_solvers(result["arms"])
