"""Recheck frozen candidates and their timestamps for a constructive study case."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy


def read(path):
    return json.loads(path.read_text())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def submissions(receipts):
    start = read(receipts / "start.json")
    excluded = receipts / "PUBLIC-OMISSIONS.json"
    omissions = read(excluded) if excluded.exists() else {}
    for folder in sorted((f for f in receipts.iterdir() if f.is_dir()), key=lambda f: int(f.name)):
        entry = read(folder / "receipt.json")
        elapsed = entry["elapsed_seconds"]
        require(0 <= elapsed <= start["seconds"] == 300, "Submission outside budget")
        require(digest(folder / "candidate.json") == entry["candidate_sha256"], "Candidate changed")
        if "report_sha256" in entry:
            require(digest(folder / "report.md") == entry["report_sha256"], "Report changed")
        for name, expected in entry.get("artifact_sha256", {}).items():
            key = f"{folder.name}/artifacts/{name}"
            if name == "native-check.json" and omissions.get(key) == expected:
                require(not (folder / "artifacts" / name).exists(), "Withheld artifact unexpectedly present")
                continue
            require(Path(name).name == name and digest(folder / "artifacts" / name) == expected,
                    "Replay artifact differs")
        yield folder, entry, read(folder / "candidate.json")


def score(case, receipts):
    assess = runpy.run_path(str(case / "verify.py"))["assess"]
    instance = read(case / "instance.json")
    baseline = assess(instance, read(case / "incumbent.json"), read(case / "baseline-bound.json"))
    best = original = baseline["lower_bound"]
    upper = baseline["upper_bound"]
    first = None
    history = []
    for folder, entry, candidate in submissions(receipts):
        elapsed = entry["elapsed_seconds"]
        observation = {"elapsed_seconds": elapsed, "sha256": entry["candidate_sha256"]}
        try:
            lower = assess(instance, candidate["witness"])["lower_bound"]
            observation["feasible"] = lower
            if lower > original and first is None:
                first = elapsed
            best = max(best, lower)
            if candidate.get("bound") is not None:
                bound = assess(instance, candidate["witness"], candidate["bound"])["upper_bound"]
                observation["upper_bound"] = bound
                upper = min(upper, bound)
        except (KeyError, ValueError, TypeError, IndexError) as exc:
            observation["rejection"] = str(exc)
        history.append(observation)
    require(best <= upper, "Contradictory certificates")
    return {"starting_feasible": original, "starting_upper": baseline["upper_bound"],
            "best_feasible": best, "certified_upper": upper, "gap": upper - best,
            "first_feasible_improvement_seconds": first, "submissions": history}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("receipts", type=Path)
    args = parser.parse_args()
    print(json.dumps(score(args.case, args.receipts), indent=2))
