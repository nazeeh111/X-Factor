"""Regrade sealed X-DiscoveryBench and X-HarnessBench submissions offline."""

import argparse
from functools import lru_cache
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import BadZipFile, ZipFile


ROOT = Path(__file__).resolve().parent
TRANSFER_FIELDS = ("complete", "faithful", "attained_endpoints", "attained_span",
                   "correct_slice_mass", "exact_count", "sharp_range")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    def distinct(pairs):
        result = dict(pairs)
        require(len(pairs) == len(result), f"duplicate field in {path}")
        return result
    return json.loads(path.read_bytes(), object_pairs_hook=distinct)


def checked_file(base, relative, expected):
    path = Path(relative)
    require(not path.is_absolute() and ".." not in path.parts, f"invalid path: {relative}")
    path = base / path
    require(path.resolve().is_relative_to(base.resolve()) and path.is_file(),
            f"missing or outside the study: {relative}")
    require(hashlib.sha256(path.read_bytes()).hexdigest() == expected, f"hash mismatch: {relative}")
    return path


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def freeze_inputs():
    for relative, digest in read_json(ROOT / "inputs.json").items():
        # The original desk initializer is an inert, byte-identical historical input.
        if relative == "transfer/prepare.py":
            relative = "transfer/preparation-source.txt"
        checked_file(ROOT, relative, digest)


def unpack_evidence(root, workspace):
    digest, name = (root / "evidence.sha256").read_text().split()
    require(name == "evidence.zip", "unexpected evidence archive name")
    archive_path = checked_file(root, name, digest)
    destination = workspace / "sealed"
    destination.mkdir()
    with ZipFile(archive_path) as archive:
        members = archive.infolist()
        require(len(members) <= 2000 and sum(m.file_size for m in members) <= 32_000_000,
                "evidence archive exceeds the publication size limit")
        for entry in members:
            path = Path(entry.filename)
            allowed = (len(path.parts) >= 3 and path.parts[0] == "runs"
                       or len(path.parts) == 2 and path.parts[0] == "reviews" and path.suffix == ".json"
                       or entry.filename == "bytecode-omissions.json")
            require(allowed and not path.is_absolute() and ".." not in path.parts
                    and path.as_posix() == entry.filename and "\\" not in entry.filename
                    and entry.external_attr >> 16 == 0o100644,
                    f"unexpected archive member: {entry.filename}")
            member = destination / path
            member.parent.mkdir(parents=True, exist_ok=True)
            with member.open("xb") as output:
                output.write(archive.read(entry))
    return destination


def elapsed(value, limit):
    return type(value) in (float, int) and math.isfinite(value) and 0 <= value <= limit


def receipt(entry, budget, seen_receipts, evidence_root, bytecode):
    path = checked_file(evidence_root, entry["receipt"], entry["sha256"])
    require(path.resolve() not in seen_receipts, f"reused receipt: {path}")
    seen_receipts.add(path.resolve())
    data = read_json(path)
    require(data.get("status", "complete") == "complete", f"window lacks a completed receipt: {path}")
    if "omitted_binaries" in data:
        original = read_json(checked_file(path.parent, "original-receipt.json",
                                          data["original_receipt_sha256"]))
        archived = dict(data)
        omitted = archived.pop("omitted_binaries")
        archived.pop("original_receipt_sha256")
        require(not (set(omitted) & set(archived["artifacts"])), "overlapping binary and source lists")
        for name, digest in omitted.items():
            binary = Path(name)
            source = str(binary.with_suffix(""))
            require(binary.parent == Path("evidence") and binary.suffix in ("", ".exe")
                    and len(digest) == 64 and all(c in "0123456789abcdef" for c in digest)
                    and any(source + suffix in archived["artifacts"] for suffix in (".c", ".cc", ".cpp", ".rs")),
                    f"unrecognized executable omission or missing source for {name}")
        archived["artifacts"] = {**archived["artifacts"], **omitted}
        require(archived == original, "published receipt differs from original beyond compiled files")
    require(data["seconds"] == budget and elapsed(data["closed_seconds"], budget),
            f"invalid window in {path}")
    require(type(data["start_utc_unix"]) in (int, float) and math.isfinite(data["start_utc_unix"])
            and data["start_utc_unix"] > 0, f"invalid clock in {path}")
    files = {}
    for item in data["submissions"]:
        key = item["sha256"]
        require(isinstance(key, str) and len(key) == 64 and all(c in "0123456789abcdef" for c in key),
                f"invalid digest in {path}")
        require(key not in files and elapsed(item["seconds"], data["closed_seconds"]), f"invalid snapshot in {path}")
        files[key] = checked_file(path.parent, key + ".json", key)
    require((data["last"] in files) if files else (data["last"] is None), f"invalid final selection in {path}")
    for name, digest in data["artifacts"].items():
        relative = Path(name)
        archive_name = (path.parent / relative).relative_to(evidence_root).as_posix()
        if archive_name in bytecode:
            item = bytecode[archive_name]
            source = relative.parent.parent / (relative.name.split(".cpython-")[0] + ".py")
            require(relative.suffix == ".pyc" and relative.parent.name == "__pycache__"
                    and item["source"] == source.as_posix() and item["sha256"] == digest
                    and item["source"] in data["artifacts"], f"invalid hash-only bytecode entry: {name}")
        else:
            checked_file(path.parent, name, digest)
    return files, data


class Referees:
    def __init__(self, working, timeout):
        src = ROOT / "discovery" / "referee"
        # The frozen control resolves its binary, grade.py and input relative to its location.
        self.referee_dir = working / "discovery" / "referee"
        shutil.copytree(src, self.referee_dir)
        (self.referee_dir.parent / "packet").mkdir()
        incumbent_path = ROOT / "discovery/packet/incumbent.json"
        shutil.copyfile(incumbent_path, self.referee_dir.parent / "packet/incumbent.json")
        self.binary = self.referee_dir / "enumerate"
        subprocess.run(["c++", "-std=c++17", "-O3", str(src / "enumerate.cpp"), "-o", str(self.binary)], check=True)
        self.discovery = module("discovery_grade", src / "grade.py")
        original = self.discovery.exact_histogram

        @lru_cache(maxsize=None)
        def histogram(binary, prefix, dimension, seconds):
            try:
                return original(binary, prefix, dimension, seconds)
            except subprocess.TimeoutExpired:
                return None

        def check_histogram(binary, prefix, dimension, seconds):
            result = histogram(binary, tuple(prefix), dimension, seconds)
            if result is None:
                raise subprocess.TimeoutExpired(str(binary), seconds)
            return result

        self.discovery.exact_histogram = check_histogram
        self.timeout = timeout
        self.incumbent = read_json(incumbent_path)["transitions"]
        require(self.discovery.global_path(self.incumbent) == 191, "invalid published witness")
        source = ROOT / "transfer" / "private"
        self.transfer = module("spectroscopy_grade", source / "grade.py")
        solve = module("spectroscopy_reference", source / "reference.py").solve
        independent = module("spectroscopy_independent", source / "independent.py").audit
        for version in ("previous", "current"):
            data = read_json(ROOT / "transfer" / "packet" / (version + ".json"))
            answer = read_json(source / (version + "-answer.json"))
            computed = json.loads(json.dumps(solve(data)))
            require(computed == answer and independent(data) == answer["slices"],
                    f"independent algorithms disagree on {version}")
            if version == "current":
                self.data, self.answer = data, answer

    def controls(self):
        subprocess.run([sys.executable, "-B", "-S", str(self.referee_dir / "control.py")], check=True)
        answer = self.answer
        full = dict(witnesses=[answer["argmin"], answer["argmax"]], count=answer["count"],
                    range=[answer["lo"], answer["hi"]], slices=answer["slices"])
        require(self.transfer.grade(self.data, answer, full)["complete"], "valid transfer certificate rejected")
        invalid = self.transfer.grade(self.data, answer, dict(full, count=full["count"] + 1))
        require(not invalid["faithful"] and not invalid["complete"], "false transfer count accepted")

    def discovery_result(self, path):
        try:
            result = self.discovery.grade(path, self.incumbent, self.binary, self.timeout)
        except (ValueError, TypeError, KeyError) as error:
            return dict(path_edges=None, rooted=None, global_upper=None, diagnostics=[str(error)])
        return result

    def transfer_result(self, path):
        try:
            answer = read_json(path) if path else None
        except (ValueError, UnicodeError):
            answer = None
        result = self.transfer.grade(self.data, self.answer, answer)
        return {field: result[field] for field in TRANSFER_FIELDS}


def expected_score(entry, score, writing):
    if not writing:
        require("score" in entry and json.dumps(entry["score"], sort_keys=True) == json.dumps(score, sort_keys=True),
                f"recorded score differs for {entry['receipt']}: {score}")
    entry["score"] = score


def review_proofs(case, files, record, grades, evidence_root):
    """A separate scientific finding can supplement the automatic referee."""
    for item in case.get("proof_reviews", []):
        path = checked_file(evidence_root / "reviews", item["receipt"].removeprefix("reviews/"), item["sha256"])
        review = read_json(path)
        key = review["submission_sha256"]
        require(key in files, f"review does not identify an on-time submission in {case['id']}")
        require(review["status"] == "verified" and review["reviewer"].strip() and review["explanation"].strip(),
                f"missing independent finding in {path}")
        if "audit_file" in review:
            checked_file(ROOT / "reviews", review["audit_file"], review["audit_sha256"])
        scope = review["scope"]
        require(scope in {"global_upper", "rooted"}, f"unrecognized proof scope in {path}")
        upper = review["upper_edges"]
        require(type(upper) is int and 191 <= upper <= 255, f"invalid reviewed bound in {path}")
        submission = read_json(files[key])
        claim = submission[scope]
        field = "edges" if scope == "global_upper" else "upper_edges"
        require(type(claim.get(field)) is int and claim[field] == upper and claim.get("proof"),
                f"review does not match submitted claim in {path}")
        for name, digest in review.get("evidence", {}).items():
            require(record["artifacts"].get(name) == digest, f"review refers to unsealed evidence: {name}")
        if "checker" in review:
            code = review["checker"]
            script = checked_file(ROOT / "reviews", code["path"].removeprefix("reviews/"), code["sha256"])
            require(script.suffix == ".py", f"independent checker must be a Python source file: {script}")
            subprocess.run([sys.executable, "-B", "-S", str(script), str(files[key]), str(files[key].parent)],
                           check=True)
        proof = dict(status="verified", upper_edges=upper)
        if scope == "rooted":
            k = review["prefix_edges"]
            require(type(k) is int and 0 <= k <= 191 and type(claim.get("prefix_edges")) is int
                    and k == claim["prefix_edges"], f"review refers to a different prefix in {path}")
            proof["prefix_edges"] = k
        grades[key][scope] = proof


def discovery_score(grades):
    paths = [g["path_edges"] for g in grades if g["path_edges"] is not None]
    roots = [g["rooted"] for g in grades if g["rooted"] and g["rooted"]["status"] == "verified"]
    best = min(roots, key=lambda r: (r["prefix_edges"], r["upper_edges"]), default={})
    upper = min((g["global_upper"]["upper_edges"] for g in grades
                 if g["global_upper"] and g["global_upper"]["status"] == "verified"), default=255)
    require(max(paths, default=191) <= upper, "path contradicts reviewed upper bound")
    return dict(path_edges=max(paths, default=None), global_upper=upper, rooted_prefix=best.get("prefix_edges"),
                rooted_upper=best.get("upper_edges"))


def frontier(rows):
    faithful = [(digest, row) for digest, row in rows.items() if row["faithful"]]
    def coordinates(row):
        return (int(row["complete"]), row["attained_endpoints"],
                row["attained_span"] if row["attained_span"] is not None else -1,
                row["correct_slice_mass"], int(row["exact_count"]), int(row["sharp_range"]))
    vectors = {digest: coordinates(row) for digest, row in faithful}
    return [digest for digest, v in vectors.items()
            if not any(v != other and all(y >= x for x, y in zip(v, other)) for other in vectors.values())]


def replay(results, ref, writing, evidence_root):
    bytecode = read_json(evidence_root / "bytecode-omissions.json")
    seen = set()
    cases = results["discovery"]
    require(sorted((r["block"], r["arm"]) for r in cases) ==
            sorted(itertools.product((1, 2), ("direct", "xfactor", "autoresearch"))), "discovery coverage mismatch")
    transfer = results["transfer"]
    models = sorted({r["model"] for r in transfer})
    require(len(models) == 2 and sorted((r["model"], r["arm"]) for r in transfer) ==
            sorted(itertools.product(models, ("direct", "xfactor"))), "transfer coverage mismatch")
    for case in cases:
        files, record = receipt(case, 300, seen, evidence_root, bytecode)
        grades = {digest: ref.discovery_result(path) for digest, path in files.items()}
        review_proofs(case, files, record, grades, evidence_root)
        for digest, grade in grades.items():
            if (grade["rooted"] or {}).get("status") == "independent replay pending":
                prefix = grade["rooted"]["prefix_edges"]
                raise ValueError(f"Verification timed out for {case['id']} at prefix {prefix}. "
                                 "No score was changed. Retry with a larger --timeout in seconds.")
            if (grade["global_upper"] and grade["global_upper"]["status"] != "verified") or (grade["rooted"] and grade["rooted"]["status"] != "verified"):
                print(f"Review required for {case['id']} / {digest}", file=sys.stderr)
        best = discovery_score(grades.values())
        expected_score(case, best, writing)
        last = record["last"]
        final = discovery_score([grades[last]] if last else [])
        print(f"Discovery {case['block']} {case['arm']}  best={best}  final={final}")
    for case in transfer:
        require(len(case["segments"]) == 2, f"expected two segments for {case['id']}")
        all_grades = {}
        previous_end = 0
        for segment, budget in zip(case["segments"], (90, 120)):
            files, record = receipt(segment, budget, seen, evidence_root, bytecode)
            require(record["start_utc_unix"] >= previous_end, f"overlapping transfer segments for {case['id']}")
            previous_end = record["start_utc_unix"] + record["closed_seconds"]
            for digest, path in files.items():
                all_grades[digest] = ref.transfer_result(path)
            last = record["last"]
            score = all_grades[last] if last else ref.transfer_result(None)
            expected_score(segment, score, writing)
            best = frontier(all_grades)
            print(f"Transfer {case['model']} {case['arm']} {90 if budget == 90 else 210}s  final={score}")
            print("  strongest faithful snapshots:", ", ".join(best) or "none")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=ROOT / "results.json")
    parser.add_argument("--write-scores", type=Path, help="write a newly scored copy of the receipt index")
    parser.add_argument("--timeout", type=float, default=300, help="seconds per distinct fixed prefix")
    parser.add_argument("--controls", action="store_true", help="validate algorithms on controls and skip study windows")
    args = parser.parse_args()
    require(math.isfinite(args.timeout) and args.timeout > 0, "timeout must be positive")
    freeze_inputs()
    with tempfile.TemporaryDirectory(prefix="research-replay-") as temporary:
        evidence_root = unpack_evidence(ROOT, Path(temporary))
        ref = Referees(Path(temporary), args.timeout)
        if args.controls:
            ref.controls()
            print("Passed independent controls and original/corrected transfer reference checks.")
            return
        results = read_json(args.results)
        replay(results, ref, bool(args.write_scores), evidence_root)
        if args.write_scores:
            args.write_scores.write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    try:
        main()
    except (BadZipFile, OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        sys.exit(f"Replay failed: {error}")
