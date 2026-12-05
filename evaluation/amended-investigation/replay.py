"""Validate the precommitment, both finite censuses, sealed answers and anonymous grades."""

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
from controls import controls as validate_controls
from grade import grade
from masked_inputs import hashes as masked_hashes
from oracle import census


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sides():
    commitment = read(BASE / "precommit.json")
    dispatch = read(BASE / "dispatch.json")
    assert digest(BASE / "precommit.json") == dispatch["first_access_precommit"]
    for name, wanted in commitment["sha256"].items():
        assert digest(BASE / name) == wanted
    layout = read(BASE / "common/layout.json")
    truth = census(layout)
    assert json.loads(json.dumps(truth)) == read(BASE / "assessment/truth.json")
    referee = BASE / "assessment" / "referee"
    expected_ref = read(referee / "reference.json")
    assert masked_hashes() == read(referee / "graded-inputs.json")
    independently_replayed = subprocess.check_output(
        [
            sys.executable,
            "-B",
            "-S",
            str(referee / "independent.py"),
            str(BASE / "common"),
        ],
        text=True,
    )
    assert json.loads(independently_replayed) == expected_ref
    assert grade(expected_ref, layout, truth)["scientific_components_of_35"] == 35
    blind = read(referee / "blind-grades.json")
    assert not blind["identity_discovered_or_inferred"]
    for identity in dispatch["masked_referee_assignment"]:
        observation = blind["submissions"][identity]
        assert observation["matched_pads"] == 24 and observation["matched_outages"] == 4
    valid_controls = validate_controls(layout, truth)
    rows = {}
    for label in ("Wren", "Larch", "Teal"):
        folder = BASE / "records" / label
        result = []
        workflow = read(folder / "workflow.json")
        assert workflow["seconds_allowed"] == 240
        for path in sorted(
            folder.glob("*/receipt.json"), key=lambda p: int(p.parent.name)
        ):
            receipt = read(path)
            omissions = path.parent / "omissions.json"
            excluded = read(omissions) if omissions.exists() else {}
            for name, wanted in receipt["sha256"].items():
                if name in excluded:
                    assert (
                        name not in ("answer.json", "report.md")
                        and excluded[name]["sha256"] == wanted
                    )
                else:
                    assert digest(path.parent / name) == wanted
            assert 0 <= receipt["elapsed"] <= 240 and (
                not result or receipt["elapsed"] > result[-1]["elapsed_seconds"]
            )
            result.append(
                dict(
                    grade(read(path.parent / "answer.json"), layout, truth),
                    elapsed_seconds=receipt["elapsed"],
                )
            )
        rows[label] = {
            "seals": result,
            "first_full_seconds": next(
                (
                    r["elapsed_seconds"]
                    for r in result
                    if r["scientific_components_of_35"] == 35
                ),
                None,
            ),
        }
    return {"controls": valid_controls, "arms": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true")
    parser.add_argument(
        "--solvers",
        action="store_true",
        help="Rerun the sealed scientist code on clean inputs",
    )
    args = parser.parse_args()
    result = sides()
    target = BASE / "results.json"
    if args.record:
        target.write_text(json.dumps(result, indent=2) + "\n")
    elif result != read(target):
        raise SystemExit("Results differ from recorded outcomes")
    print(
        json.dumps(
            {
                label: {
                    "score": row["seals"][-1]["scientific_components_of_35"],
                    "first_scientifically_complete": row["first_full_seconds"],
                }
                for label, row in result["arms"].items()
            }
        )
    )

    if args.solvers:
        work = BASE / ".work"
        work.mkdir(exist_ok=True)
        for label in result["arms"]:
            src = BASE / "records" / label / "1"
            with tempfile.TemporaryDirectory(
                dir=work, ignore_cleanup_errors=True
            ) as tmp:
                desk = Path(tmp) / "desk"
                shutil.copytree(BASE / "common", desk)
                shutil.copyfile(src / "solve.py", desk / "solve.py")
                out = subprocess.check_output(
                    [sys.executable, "-B", "-S", "solve.py"], cwd=desk, text=True
                )
                actual = (
                    read(desk / "answer.json")
                    if (desk / "answer.json").exists()
                    else json.loads(out)
                )
                if actual != read(src / "answer.json"):
                    raise ValueError(f"{label} did not reproduce its sealed answer")
                print(f"{label} reproduced its exact submitted answer.")
