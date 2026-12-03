"""Validate submission receipts and independently recheck the published numerical results."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from score import digest, read, require, score, submissions

ROOT = Path(__file__).resolve().parent


def unpack(archive, destination):
    with ZipFile(archive) as bundle:
        for member in bundle.infolist():
            target = (destination / member.filename).resolve()
            require(target.is_relative_to(destination.resolve()) and not member.is_dir(), "Invalid archive path")
            target.parent.mkdir(parents=True, exist_ok=True)
            with bundle.open(member) as source, target.open("xb") as output:
                shutil.copyfileobj(source, output)


def frontier(case, receipts):
    check = runpy.run_path(str(case / "verify_q8.py"))["check"]
    incumbent = check(read(case / "q8-incumbent.json")["edges"])
    require(incumbent["valid"], "Invalid starting graph")
    best = incumbent["edge_count"]
    for _, _, candidate in submissions(receipts):
        graph = candidate["witness"]
        result = check(graph["edges"] if isinstance(graph, dict) else graph)
        if result["valid"]:
            best = max(best, result["edge_count"])
    return best


def sorting(case, receipts):
    failures = runpy.run_path(str(ROOT / "review/sorting.py"))["failures"]
    baseline = read(case / "baseline.json")
    require(failures(baseline) == 0, "Invalid sorting incumbent")
    size = len(baseline["comparators"])
    missed = None
    for _, _, candidate in submissions(receipts):
        for name in ("witness", "near_miss"):
            network = candidate.get(name)
            if network is None:
                continue
            count = len(network["comparators"])
            errors = failures(network)
            if errors == 0:
                size = min(size, count)
            if count <= 50:
                missed = errors if missed is None else min(missed, errors)
    return size, missed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deep", action="store_true", help="Recompute the transfer and public-case search proofs with C++17")
    args = parser.parse_args()
    for name, item in read(ROOT / "case-commitments.json").items():
        manifest = ROOT / name / "SHA256SUMS"
        require(digest(manifest) == item["public_manifest_sha256"], "Case commitment differs: " + name)
        for line in manifest.read_text().splitlines():
            expected, filename = line.split(maxsplit=1)
            require(Path(filename).name == filename and digest(manifest.parent / filename) == expected,
                    "Participant input differs: " + filename)
    fixed = read(ROOT / "protocol-freeze.json")
    for name, expected in fixed["sha256"].items():
        require(digest(ROOT / name) == expected, f"Protocol differs: {name}")
    candidate = read(ROOT / "candidate-freeze.json")
    require(digest(ROOT / "REPLICATION.md") == candidate["replication_protocol_sha256"], "Replication plan differs")
    encoded = json.dumps(candidate["files"], sort_keys=True, separators=(",", ":")).encode()
    require(hashlib.sha256(encoded).hexdigest() == candidate["candidate_runtime_sha256"],
            "Candidate runtime manifest differs")
    for row in read(ROOT / "results.json")["runs"]:
        case = ROOT / row["case"]
        archive = ROOT / row["archive"]
        require(digest(archive) == row["sha256"], "Archive hash differs")
        with tempfile.TemporaryDirectory() as work:
            receipts = Path(work)
            unpack(archive, receipts)
            if row["case"] == "frontier":
                outcome = frontier(case, receipts)
                require(outcome == row["feasible"], "Frontier construction differs")
                print(f"{archive.stem}: {outcome} C4-free edges")
                continue
            if row["case"] == "sorting":
                size, near = sorting(case, receipts)
                require((size, near) == (row["feasible"], row["near_miss_failures"]), "Sorting scores differ")
                print(f"sorting / {archive.stem}: valid size {size}, best <=50 comparator miss count {near}")
                continue
            result = score(case, receipts)
            require(result["best_feasible"] == row["feasible"] and result["certified_upper"] == row["standard_upper"],
                    "Primary scores differ")
            if row["case"] == "development":
                judge = runpy.run_path(str(ROOT / "review/development.py"))["verify"]
                final = max(receipts.glob("*/receipt.json"), key=lambda f: read(f)["elapsed_seconds"]).parent
                shutil.copy2(case / "instance.json", final / "instance.json")
                exact = judge(final)
                require(exact["strongest_verified_upper_bound"] == row["upper"], "Supplemental proof differs")
            print(f"{row['case']} / {archive.stem}: feasible {result['best_feasible']}, "
                  f"standard upper {result['certified_upper']}")
    if args.deep:
        solver = ROOT / "review/telemetry/exact.py"
        instance = ROOT / "transfer/instance.json"
        for threshold, verdict in [(109, "feasible"), (110, "infeasible")]:
            subprocess.run([sys.executable, str(solver), str(instance), str(threshold), "--expect", verdict], check=True)
        subprocess.run([sys.executable, str(ROOT / "sorting/review/replay.py")], check=True)
        case = ROOT / "frontier"
        log = subprocess.check_output(["sh", str(case / "replay-through-nine.sh")], text=True)
        require(log.splitlines() == (case / "independent-results.log").read_text().splitlines(),
                "Deep cube exhaustion differs")
        print("Independently reproduced the cube exclusion through radius nine.")


if __name__ == "__main__":
    main()
