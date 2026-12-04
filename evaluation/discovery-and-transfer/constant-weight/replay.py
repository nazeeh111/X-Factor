"""Verify the frozen sources, independent score, submissions and native treatment offline."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
COMMITMENT = "be247030bd065bedcc36f63744bcf3fb22e2cbaf357f5aec6fffc0fa5c3bd8c9"
RECEIPT = "3bd45f913e272d3a26291b45d9c1ba4451e298ded220d3511818b549e1e770d5"
EXPECTED_ENGINE = "f1f8e860963db2a4e16fa658504281ca96747378"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def digest(data):
    return sha256(data).hexdigest()


def check(verify, path, candidate, *, valid=True):
    path.write_text(json.dumps(candidate))
    result = subprocess.run([sys.executable, "-B", verify, path], capture_output=True, text=True, timeout=10)
    require(result.returncode == (0 if valid else 1), "Unexpected referee exit.")
    verdict = json.loads(result.stdout)
    require(verdict["valid"] is valid, "Unexpected referee verdict.")
    return verdict


def main():
    receipt = (HERE / "trial.json").read_bytes()
    require(digest(receipt) == RECEIPT, "Archived trial receipt mismatch.")
    trial = json.loads(receipt)
    opens = trial["window"]["opens"]
    closes = trial["window"]["closes"]
    require(closes - opens == trial["window"]["budget_seconds"] == 180, "Budget mismatch.")
    require(trial["engine_revision"] == EXPECTED_ENGINE, "Unexpected frozen engine revision.")
    with ZipFile(HERE / "frozen.zip") as frozen, TemporaryDirectory() as scratch:
        names = frozen.namelist()
        require(len(names) == len(set(names)), "Duplicate archive entries.")
        commitment = frozen.read("referee/commitment.sha256")
        require(digest(commitment) == COMMITMENT, "Frozen protocol mismatch.")
        hashes = {}
        for line in commitment.decode().splitlines():
            expected, name = line.split(maxsplit=1)
            require(digest(frozen.read(name)) == expected, f"Frozen content mismatch for {name}.")
            hashes[name] = expected

        referee = Path(scratch) / "score.py"
        referee.write_bytes(frozen.read("referee/score.py"))
        path = Path(scratch) / "candidate.json"
        rows = frozen.read("referee/published.bits").decode().splitlines()
        require(len(rows) == 25 and all(len(row) == 22 and row.count("1") == 8 for row in rows),
                "Malformed published witness.")
        words = [int(row, 2) for row in rows]
        incumbent = json.loads(frozen.read("desks/direct/incumbent.json"))
        require(incumbent == {"words": words}, "Published witness differs from the frozen participant input.")
        pairs = [(left ^ right).bit_count() for left, right in combinations(words, 2)]
        published = check(referee, path, incumbent)["score"]
        require(published == 25 and len(pairs) == 300 and min(pairs) == 10, "Published score mismatch.")
        control_receipt = json.loads(frozen.read("referee/controls.json"))
        require(check(referee, path, {"words": [255]})["score"] == control_receipt["valid_single_word"],
                "Valid control mismatch.")
        invalid = {
            "duplicate": words + words[:1],
            "too_close": [255, 383],
            "wrong_weight": [127],
            "out_of_range": [2**22 + 127],
            "boolean": [True],
        }
        for name, example in invalid.items():
            verdict = check(referee, path, {"words": example}, valid=False)
            require(verdict["reason"] == control_receipt["rejected"][name], f"Invalid control mismatch for {name}.")

        scores = {}
        for row in trial["observations"]:
            arm = row["arm"]
            when = row["observed_at"]
            require(arm in {"direct", "xfactor"} and arm not in scores, "Unexpected submission history.")
            require(opens <= when < closes and when - opens == row["seconds"], "Submission outside the window.")
            data = frozen.read("referee/archive/" + row["source"])
            require(digest(data) == row["sha256"], "Archived submission mismatch.")
            candidate = json.loads(data)
            score = check(referee, path, candidate)["score"]
            require(row["sha256"] == hashes["desks/direct/incumbent.json"],
                    "Sealed witness differs from the published incumbent.")
            scores[arm] = {"score": score, "gain": score - published, "observed_seconds": round(row["seconds"], 3)}

        native = trial["native"]
        require(native["status"] == "active" and native["learning"] == "off", "Unexpected native experiment mode.")
        history = native["history"]
        require(len(history) == 2, "Expected a baseline check and a final check.")
        registered = {
            name: hashes["desks/direct/" + name]
            for name in ("probe.py", "incumbent.json", "objective.txt", "SOURCES.md")
        }
        native_seconds = []
        for attempt, entry in enumerate(history, 1):
            response, verdict = entry["response"], entry["check"]
            timestamp = entry["completed"]
            require(opens <= timestamp < closes and response["request_id"].endswith(f"-{attempt}"),
                    "Native response has the wrong request or is outside the window.")
            require(response["certificate"] == incumbent and verdict["status"] == "partial"
                    and verdict["progress_metric"]["value"] == published
                    and verdict["evidence_sha256"] == registered, "Native checked evidence mismatch.")
            native_seconds.append(round(timestamp - opens, 3))
        require(set(scores) == {"direct", "xfactor"} and scores["direct"]["score"] == scores["xfactor"]["score"],
                "Expected an observed tie.")
        print(json.dumps(dict(published=published, upper=22*21//14, outcome="tie", arms=scores,
                              native_checked_seconds=native_seconds,
                              failed_controls=len(invalid), compute_deviation=trial["compute_deviation"]), indent=2))


if __name__ == "__main__":
    main()
