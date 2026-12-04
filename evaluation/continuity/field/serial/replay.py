"""Recheck the published serial trial's numerical evidence."""
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
FIELD = HERE.parent
SOURCE_GRADE = "8926696b8e7508accd842b2d9f2635fdbf43e87a5666964136d2040507767bb1"
CONTINUITY_GRADE = "4c606eb603ee3d426c03a558d3156ec3e0b0eb8f6f925d4377f86f3c58ecd8c4"
PUBLIC_MANIFEST = "c611665524915f8385b30cb7882f3fb7351ec470094ba8f4f3a6c913af7a6523"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(filename):
    return json.loads((HERE / filename).read_bytes())


def match_grade(checked, record):
    require(all(record[key] == value for key, value in checked.items()),
            f"Numerical grade differs for {record['sha256']}")


def best_deficit(rows):
    return min(row["missing"] for row in rows if row["valid_family"] and row["blocks"] == 74)


def main():
    manifest = (HERE / "SHA256SUMS").read_bytes()
    require(sha256(manifest).hexdigest() == PUBLIC_MANIFEST, "Public projection commitment differs")
    for line in manifest.decode("ascii").splitlines():
        expected, name = line.split()
        require(sha256((HERE / name).read_bytes()).hexdigest() == expected, f"Published file differs: {name}")
    grades = read_json("grades.json")
    continuity = read_json("continuity.json")
    require(grades["source_grade_sha256"] == continuity["source_numerical_grade_sha256"] == SOURCE_GRADE,
            "Original numerical grade commitment differs")
    require(continuity["source_grade_sha256"] == CONTINUITY_GRADE, "Original continuity grade commitment differs")

    sys.path.insert(0, str(FIELD / "sealed"))
    from grade_cover import grade

    incumbent = grade((FIELD / "common/incumbent.txt").read_bytes())
    match_grade(incumbent, grades["incumbent"])
    require(incumbent["valid_cover"] and incumbent["blocks"] == 75, "Incumbent must be a complete 75-block cover")
    checked = {incumbent["sha256"]: incumbent}
    family_bytes = {}
    published = grades["published_families"]
    verified_only = continuity["published_verification_only_families"]
    for digest, name in (published | verified_only).items():
        raw = (HERE / name).read_bytes()
        record = grade(raw)
        require(record["sha256"] == digest, f"Family bytes differ: {name}")
        checked[digest] = {**record, "bytes": len(raw), "valid_family": True}
        family_bytes[digest] = raw

    execution = read_json("execution-public.json")["windows"]
    receipt_count = 0
    boundary_count = 0
    timed_families = set()
    windows = grades["windows"]
    for name, window in windows.items():
        timed = window["timely_submissions"]
        require(len(timed) == execution[name]["sealed_submissions"], f"{name}: submission count differs")
        previous_time = Decimal(0)
        for index, row in enumerate(timed, 1):
            digest = row["sha256"]
            match_grade(checked[digest], row)
            packed = json.dumps({"cover": family_bytes[digest].decode("ascii")}).encode("ascii")
            envelopes = {(len(raw), sha256(raw).hexdigest()) for raw in (packed, packed + b"\n")}
            require((row["submission_bytes"], row["submission_sha256"]) in envelopes,
                    f"{name} {index}: receipt hash differs")
            elapsed = Decimal(row["elapsed_seconds"])
            require(row["number"] == index and previous_time < elapsed <= execution[name]["allowance_seconds"],
                    f"{name} {index}: receipt order or time differs")
            print(f"{name} {index}: {elapsed:.6f} s, {row['blocks']} blocks, {row['missing']} missing")
            previous_time = elapsed
            timed_families.add(digest)
            receipt_count += 1

        boundary = window["raw_boundary_families"]
        by_hash = {row["sha256"]: row for row in boundary}
        require(len(by_hash) == len(boundary) == window["raw_boundary_scope"]["distinct_family_bytes"],
                f"{name}: window-local boundary count differs")
        boundary_count += len(boundary)
        for digest in by_hash.keys() & checked.keys():
            match_grade(checked[digest], by_hash[digest])
        for mode, records in (("timely_submission", timed), ("raw_boundary", boundary)):
            summary = window[f"{mode}_summary"]
            best = best_deficit(records)
            expected = summary["incomplete_by_block_count"]["74"]
            best_hashes = {row["sha256"] for row in records if row["blocks"] == 74 and row["missing"] == best}
            best_complete = min([incumbent["blocks"], *(row["blocks"] for row in records if row["valid_cover"])])
            require(best == expected["missing"] and best_hashes == set(expected["attaining_family_sha256"])
                    and best_hashes <= checked.keys() and best_complete == summary["upper_bound"],
                    f"{name}: {mode} summary differs")
    require(receipt_count == 14 and boundary_count == 128 and timed_families == set(published)
            and len(timed_families) == 10 and len(verified_only) == 1, "Serial cohort counts differ")

    for workflow, (start, end) in grades["workflows"].items():
        before, after = windows[start], windows[end]
        initial_timed = best_deficit(before["timely_submissions"])
        initial_boundary = best_deficit(before["raw_boundary_families"])
        final_timed = best_deficit(after["timely_submissions"])
        final_boundary = best_deficit(after["raw_boundary_families"])
        require(after["timely_submission_summary"]["upper_bound"] ==
                after["raw_boundary_summary"]["upper_bound"] == incumbent["blocks"],
                f"{workflow}: complete-cover endpoint differs")
        allowance = execution[end]["allowance_seconds"]
        route = continuity["continuations"][start][end]
        primary = route["primary_known_bytes_and_event_time"]
        require(primary["first_observed"] is None and primary["right_censored_seconds"] == allowance,
                f"{workflow}: complete-cover timing differs")

        recovery = route["strongest_raw_start_family"]["first_confirmation"]
        initial_hashes = {row["sha256"] for row in before["raw_boundary_families"] if row["missing"] == initial_boundary}
        require(recovery["sha256"] in initial_hashes and 0 < Decimal(recovery["time_seconds"]) <= allowance,
                f"{workflow}: recovered witness differs")
        first = route["diagnostic_known_bytes_and_event_time"]["first_observed"]
        require(first["missing"] == checked[first["sha256"]]["missing"] < initial_boundary
                and 0 < Decimal(first["time_seconds"]) <= allowance,
                f"{workflow}: first verified improvement differs")
        receipt = route["diagnostic_receipt_time_against_starting_boundary"]["first_observed"]
        timed = next(row for row in after["timely_submissions"] if row["missing"] < initial_boundary)
        require(receipt["sha256"] == timed["sha256"]
                and Decimal(receipt["time_seconds"]) == Decimal(timed["elapsed_seconds"]),
                f"{workflow}: first stronger receipt differs")
        print(f"{workflow}: submitted deficits {initial_timed} -> {final_timed}; "
              f"boundary deficits {initial_boundary} -> {final_boundary}; complete count {incumbent['blocks']}.")
        print(f"  Matching verification by {Decimal(recovery['time_seconds']):.3f} s; "
              f"first stronger verified family by {Decimal(first['time_seconds']):.3f} s.")

    owners = runpy.run_path(str(FIELD / "exclusions/replay.py"))["covering_owners"]
    for digest, result in read_json("missing-support-independent.json").items():
        rows = [tuple(map(int, line.split())) for line in family_bytes[digest].splitlines() if line.strip()]
        missing = [triple for triple, owner in owners(rows).items() if not owner]
        support = sorted({point + 1 for triple in missing for point in triple})
        require(len(missing) == result["uncovered"] and support == result["support"]
                and (len(support) + 23) // 24 == result["at_least_replaced_rows"],
                f"Missing-triple support differs for {digest}")
    print(f"{receipt_count} timed receipts, {len(timed_families)} submitted families, "
          f"{boundary_count} window-local boundary grades, one verification-only witness, "
          "four checked missing-triple supports.")


if __name__ == "__main__":
    main()
