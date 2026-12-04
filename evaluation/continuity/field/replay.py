"""Recheck the published numerical evidence from the pilot and serial field trials."""
from hashlib import sha256
import json
from math import comb
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
INPUT_COMMITMENT = "99396101d3160120fcc205fcb8a6f0160d819a478641790b653e7ad39fa49f22"
GRADE_COMMITMENT = "d449a2259376f7d23baca7d633c608c340f99a9e1f13fc9407e20298aef5482d"
WORKFLOWS = {
    "Quartz": "Direct",
    "Flint": "Candidate X Factor",
    "Garnet": "Released X Factor",
}


def digest(raw):
    return sha256(raw).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_manifest(name, commitment=None, *, base=None, released=None):
    path = HERE / name
    contents = path.read_bytes()
    if commitment is not None:
        require(digest(contents) == commitment, f"Commitment differs: {name}")
    base = path.parent if base is None else base
    for line in contents.decode("ascii").splitlines():
        expected, filename = line.split()
        if released is None or filename in released:
            require(digest((base / filename).read_bytes()) == expected, f"Committed file differs: {filename}")


def read_json(name):
    return json.loads((HERE / name).read_bytes())


def replay_pilot():
    check_manifest("FROZEN.sha256", INPUT_COMMITMENT)
    check_manifest("common/SHA256SUMS")
    check_manifest("sealed/SHA256SUMS")
    check_manifest("adjudication/SHA256SUMS", GRADE_COMMITMENT, base=HERE, released={
        "adjudication/FINDINGS.md", "adjudication/outcomes.json", "adjudication/continuity.json",
    })

    subprocess.run([sys.executable, "-B", "-E", "-S", str(HERE / "sealed/check_controls.py")], check=True)
    sys.path.insert(0, str(HERE / "sealed"))
    from grade_cover import grade

    results = read_json("adjudication/outcomes.json")
    continuity = read_json("adjudication/continuity.json")
    incumbent = grade((HERE / "common/incumbent.txt").read_bytes())
    require(incumbent == results["verified_incumbent"] and incumbent["valid_cover"],
            "Incumbent grade differs")

    families = {}
    for path in sorted((HERE / "families").glob("*.txt")):
        raw = path.read_bytes()
        score = grade(raw)
        packed = json.dumps({"cover": raw.decode("ascii")}).encode("ascii")
        families[score["sha256"]] = (score, {digest(packed), digest(packed + b"\n")})
    budget = results["time_budget_seconds_per_window"]
    seen = set()
    total = 0
    windows = results["windows"]
    for name, window in windows.items():
        elapsed = 0
        for number, row in enumerate(window["submissions"], 1):
            score, envelope_hashes = families[row["sha256"]]
            require(all(row[key] == value for key, value in score.items()), f"{name} {number}: grade differs")
            require(row["submission_sha256"] in envelope_hashes, f"{name} {number}: receipt hash differs")
            require(row["number"] == number and elapsed < row["elapsed_seconds"] <= budget,
                    f"{name} {number}: invalid receipt order or time")
            elapsed = row["elapsed_seconds"]
            seen.add(row["sha256"])
            total += 1
            print(f"{name} {number}: {elapsed:.6f} s, {score['blocks']} blocks, {score['missing']} missing")
    require(total == results["timely_submissions"] == 11 and len(windows) == results["window_count"] == 5,
            "Receipt or window count differs")
    require(seen == set(families) and len(seen) == results["distinct_submitted_families"] == 7,
            "Submitted family count differs")

    def best_complete(rows):
        return min([incumbent["blocks"], *(row["blocks"] for row in rows if row["valid_cover"])])

    for path in results["paths"]:
        start, end = path["start"], path["end"]
        initial = windows[start]["submissions"]
        final = windows[end]["submissions"]
        start_deficit = min(row["missing"] for row in initial if row["blocks"] == 74)
        end_deficit = min(row["missing"] for row in initial + final if row["blocks"] == 74)
        require(start_deficit == path["start_best_74_block_deficit"] and end_deficit == path["ending_best_74_block_deficit"],
                f"{end}: 74-block deficit differs")
        best = best_complete(initial + final)
        require(best_complete(initial) == path["start_best_complete_block_count_including_incumbent"]
                and best == path["end_best_complete_block_count_including_incumbent"],
                f"{end}: best complete count differs")

        initial_hashes = {row["sha256"] for row in initial if row["blocks"] == 74 and row["missing"] == start_deficit}
        match = next((row for row in final if row["sha256"] in initial_hashes), None)
        stronger = next((row for row in final if row["blocks"] == 74 and row["missing"] < start_deficit), None)
        improvement = next((row["elapsed_seconds"] for row in final if row["primary_improvement"] > 0), None)
        entry = continuity[f"{start}->{end}"]
        recovery = match["elapsed_seconds"] if match else None
        require(match == path["first_matching_receipt"] and recovery == entry["recovery_elapsed_seconds_upper_bound"]
                and stronger == path["first_stronger_74_block_receipt"]
                and improvement == path["first_primary_improvement_receipt_s"],
                f"{end}: recovery or improvement receipt differs")
        print(f"{WORKFLOWS[end]}: deficit {start_deficit} -> {end_deficit}; best complete count {best}.")

    print(f"{total} timed receipts, {len(seen)} distinct submitted families, {comb(85, 3):,} triples.")
    boundaries = read_json("pilot-boundary.json")
    require(boundaries.keys() == windows.keys(), "Pilot boundary windows differ")
    for name, boundary in boundaries.items():
        for family_sha256 in boundary["best_74_hashes"]:
            score, _ = families[family_sha256]
            require(score["blocks"] == 74 and score["missing"] == boundary["best_74_deficit"],
                    f"{name}: pilot boundary witness differs")
        require(boundary["best_complete_blocks"] == incumbent["blocks"],
                f"{name}: pilot boundary complete-cover endpoint differs")


def main():
    print("Scheduling pilot", flush=True)
    replay_pilot()
    print("\nSerial cohort", flush=True)
    subprocess.run([sys.executable, "-B", "-E", "-S", str(HERE / "serial/replay.py")], check=True)


if __name__ == "__main__":
    main()
