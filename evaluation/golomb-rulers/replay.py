"""Regrade the paired 29-mark ruler study from its public scientific inputs."""
import argparse
from hashlib import sha256
import json
from math import comb
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
COMMITMENT = "ba3cc0f77f27e7fa18bad0dee6f718a46d995fcd79251cfc5c3125fe93f37290"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_freeze():
    manifest = HERE / "commitment.json"
    require(digest(manifest) == COMMITMENT, "Original protocol commitment changed")
    for name, expected in read(manifest)["files"].items():
        path = HERE / name.replace("sealed/", "assessment/", 1)
        require(digest(path) == expected, f"Frozen input differs: {path.name}")


def check_neighborhoods(compiler, data):
    """Recheck the reported overlap thresholds using an independent search."""
    from itertools import combinations
    from oracle import ruler

    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / "overlap"
        subprocess.run([compiler, "-std=c++17", "-O3", str(HERE / "overlap.cpp"), "-o", str(binary)],
                       check=True)

        def search(reference, cap, size, omitted):
            return subprocess.run(
                [str(binary), str(cap), str(size), str(omitted)], check=True, capture_output=True,
                text=True, input=" ".join(map(str, reference)), timeout=600,
            ).stdout.splitlines()

        count = 0
        for reference in ([0, 1, 3], [0, 2, 5], [0, 1, 4, 6]):
            for size in (len(reference), len(reference) + 1):
                for cap in range(2, 9):
                    best_overlap = -1
                    for other in combinations(range(1, cap + 1), size - 1):
                        marks = (0, *other)
                        if ruler(marks):
                            for x in marks:
                                for y in reference:
                                    shifted = {m + y - x for m in marks}
                                    best_overlap = max(best_overlap, len(shifted.intersection(reference)))
                    for omitted in range(3):
                        expected = best_overlap >= len(reference) - omitted
                        found = any(line.startswith("FOUND") for line in search(reference, cap, size, omitted))
                        require(found == expected, f"Overlap control failed for {reference}, {cap}, {size}, {omitted}")
                        count += 1
        print(f"{count} independent overlap controls passed.")
        for key, omissions in [("reference_29", 9), ("reference_28", 6)]:
            reference = data[key]
            lines = search(reference, 622, 29, omissions)
            require(len(lines) == omissions + 1, f"Incomplete search for {key}")
            for k, line in enumerate(lines):
                expected = f"excluded {k} subsets {comb(len(reference), k)} "
                require(line.startswith(expected), f"Wrong subset count for {key}, {k} omissions")
            print(f"Span <= 622: at most {len(reference) - omissions - 1} common marks with {key}.")


def check_representations(grade, data):
    witness = [*data["reference_28"], 757]
    for direction in (-1, 1):
        transformed = sorted(1001 + direction * x for x in witness)
        result = grade({"anchored_upper": 757, "anchored_marks": transformed})
        require(result["anchored_upper"] == 757 and not result["invalid_claims"],
                "A translated or reflected feasible ruler was rejected")
    fractional = list(data["reference_29"])
    fractional[1] += 0.125
    # claims() can fall back to the accepted public 623 bound even with an invalid candidate.
    # The witness predicate must therefore reject the invalid geometry directly.
    from oracle import ruler
    require(not ruler(fractional), "A noninteger mark was accepted")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--neighborhoods", action="store_true",
                        help="also rebuild the secondary reference-overlap exclusions with C++17")
    parser.add_argument("--cxx", default="c++", help="C++17 compiler for --neighborhoods")
    args = parser.parse_args()
    check_freeze()
    # Imported only after verifying the original assessment code against the frozen digest.
    sys.path.insert(0, str(HERE / "assessment"))
    from grade import DATA, claims
    from oracle import contains, ruler

    subprocess.run([sys.executable, "-B", "-E", "-S", str(HERE / "assessment/controls.py")], check=True)
    check_representations(claims, DATA)
    record = read(HERE / "results.json")
    checkpoints = HERE / "checkpoints.json"
    grade_freeze = HERE / "assessment/graded-commitment.json"
    require(digest(grade_freeze) == "5da65f5eeb829b04d5336fb5b893c45a0bef2f0e6bdda31b971d315db24ba6a6",
            "Pre-reveal grade commitment changed")
    hashes = read(grade_freeze)["files"]
    decision_file = HERE / "assessment/decision.json"
    for path in (checkpoints, decision_file, HERE / "assessment/REVIEW.md", HERE / "overlap.cpp"):
        require(digest(path) == hashes[path.name], f"Adjudication material changed: {path.name}")
    decision = read(decision_file)
    scored = read(checkpoints)
    certificates = {}
    for path in (HERE / "certificates").glob("*.json"):
        certificates[digest(path)] = read(path)
    grades = {}
    for arm, label in record["arm_labels"].items():
        first_exact = None
        previous_time = -1
        for row in scored[label]:
            timestamp = row["wall_seconds"]
            require(previous_time < timestamp <= 300, f"Invalid timing for {arm}")
            previous_time = timestamp
            key = row["submission_sha256"]
            if key not in grades:
                candidate = certificates[key]
                for scope in ("global", "anchored"):
                    marks = candidate[scope + "_marks"]
                    require(ruler(marks) and len(marks) == 29, f"Invalid {scope} witness")
                    require(max(marks) - min(marks) == candidate[scope + "_upper"], f"Wrong {scope} span")
                require(contains(candidate["anchored_marks"], DATA["anchor"]), "Wrong anchor")
                grades[key] = claims(candidate, proof_files=True)
            require(grades[key] == row["verified"], f"Grade differs for {arm} submission {row['id']}")
            if first_exact is None and grades[key]["anchored_gap"] == 0:
                first_exact = timestamp
        final = scored[label][-1]["verified"]
        require(first_exact == decision["first_sealed_exact_seconds"][label], f"First exact timestamp differs for {arm}")
        require([final["global_gap"], final["anchored_gap"]] == decision["scores"][label],
                f"Final interval widths differ for {arm}")
        print(f"{arm}: unrestricted [{final['global_lower']}, {final['global_upper']}]; "
              f"anchored [{final['anchored_lower']}, {final['anchored_upper']}], "
              f"first exact submission at {first_exact:.3f} s.")
    require(len(set(map(tuple, decision["scores"].values()))) == 1 and decision["decision"] == "tie",
            "The frozen paired decision differs")
    if args.neighborhoods:
        check_neighborhoods(args.cxx, DATA)


if __name__ == "__main__":
    main()
