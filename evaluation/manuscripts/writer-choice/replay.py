"""Replay the checked data and verify the bindings of the historical blind writing grades."""
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    grader = read("blind-grade.json")
    assignment = read("assignment.json")
    for name, expected in grader["source_sha256"].items():
        path = ROOT / name if name == "rubric.md" else ROOT / "inputs/raw" / name
        if name == "rubric.md":
            original = gzip.decompress((ROOT / "inputs/rubric-as-graded.md.gz").read_bytes())
            if path.read_text().split() != original.decode().split():
                raise ValueError("Displayed rubric differs from the frozen wording")
            actual = hashlib.sha256(original).hexdigest()
        else:
            actual = digest(path)
        if actual != expected:
            raise ValueError(f"Changed blind-grading material: {name}")
    counts = {}
    for release in ("R1", "R2"):
        source = read(f"inputs/{release}.json")
        columns = list(zip(*(row[1:] for row in source["rows"])))
        scale = source["ticks_per_ms"]
        counts[release] = [sum(t <= 12*scale for t in column) for column in columns]
        if sum(map(sum, columns)) != 560:
            raise ValueError("Aggregate ticks changed")
        if release == "R2" and [max(column)/scale for column in columns] != [13.75, 12.75]:
            raise ValueError("Corrected peaks changed")
    if counts != {"R1": [5, 3], "R2": [4, 4]}:
        raise ValueError("Threshold decision differs")
    receipt = read("upstream-receipt.json")
    for key, item in assignment.items():
        grade = grader["submissions"][key[-1]]
        sha = digest(ROOT / "drafts" / grade["filename"])
        score = sum(c["points"] for c in grade["criteria"])
        if sha != grade["sha256"] or item["score"] != score or score != grade["total"]:
            raise ValueError(f"Frozen draft or grade differs: {key}")
        if not 0 <= item["time"]["elapsed"] <= item["time"]["allowance"]:
            raise ValueError("Invalid author window")
        if item["method"].startswith("pinned PaperOrchestra"):
            if sha != receipt["draft_sha256"] or item["time"]["sha256"] != receipt["response_sha256"]:
                raise ValueError("Pinned writer binding differs")
        print(f"{item['method']}: {score}/10")
    print("Source decision reproduced. Scores are the historical blind reader's assessments.")


if __name__ == "__main__":
    main()
