"""Commit raw bytes once. Verify the same files in either source location."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

import tasks

BASE = Path(__file__).resolve().parent
FILES = (
    "R04.txt", "R05.txt", "R06.txt", "PROVENANCE.md", "REVIEW.md", "RUBRIC.md",
    "controls.json", "costs.json", "independent.py", "reference.py", "seal.py",
    "selftest.py", "tasks.py", "truth.json",
)
DOMAINS = {"R04": "mathematics", "R05": "physical science", "R06": "engineering"}
FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def manifest(when):
    datetime.strptime(when, FORMAT)
    artifacts = {}
    for name in FILES:
        p = BASE/name
        if not p.is_file() or p.is_symlink():
            raise ValueError("release member missing or linked: "+name)
        artifacts[name] = sha(p.read_bytes())
    digest = sha(json.dumps(artifacts, sort_keys=True, separators=(",", ":")).encode())
    spec = {}
    if tasks.ids() != sorted(DOMAINS):
        raise ValueError("unexpected task identifiers")
    for task in tasks.ids():
        points = tasks.WEIGHTS[task]
        if sum(points) != 100 or len(tasks.grade(task, {})["checks"]) != len(points):
            raise ValueError("rubric mismatch")
        h = sha(tasks.packet(task).encode("utf8"))
        if h != artifacts[task+".txt"]:
            raise ValueError("packet export is not byte exact")
        spec[task] = dict(discipline=DOMAINS[task], packet_sha256=h,
                          science_points_in_check_order=points)
    return dict(
        study="X-HarnessBench", track="confirmation", version="1.0.0",
        frozen_utc=when, artifacts_sha256=artifacts, bundle_sha256=digest,
        bundle_encoding=("SHA-256 of artifacts_sha256 serialized as UTF-8 JSON with sorted keys, "
                         "compact separators and no trailing newline. Each file digest covers raw bytes."),
        design={
            "scope": "Three original bounded investigations. One complete input with an inherited claim and corrected evidence per case.",
            "delivery": "One single-stage packet per fresh investigator, with all original and corrected inputs together.",
            "target": "600 seconds of work on one core, with the Python standard library. No participant model pilot.",
            "answer": "Up to 32768 UTF-8 bytes. One JSON object with unique declared keys, bounded integer literals, printable ASCII strings and at most two list levels.",
            "score": "Sum the listed points for passed checks in s01, s02, ... order and divide by 100. Missing or invalid answers earn zero.",
            "completion": "All scientific checks pass. Require separate replay of actual derivation and evidence review for independent verification.",
            "rubric": "The exact contracts, partial-credit rules and proof checks are committed in the packet files, RUBRIC.md and tasks.py.",
            "blindness": "Withhold the source, key, controls and all scientific feedback from investigators through the last window. Retire the exposed cases from future blind tests.",
        }, tasks=spec)


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True)+"\n").encode("utf8")


def verify(path):
    raw = path.read_bytes()
    saved = json.loads(raw)
    obj = manifest(saved["frozen_utc"])
    if raw != encode(obj):
        raise ValueError("commitment mismatch")
    return obj["bundle_sha256"]


def main(argv):
    if len(argv) != 2 or argv[0] not in ("freeze", "verify"):
        raise SystemExit("usage: seal.py (freeze|verify) PATH")
    dest = Path(argv[1])
    if argv[0] == "freeze":
        obj = manifest(datetime.now(timezone.utc).strftime(FORMAT))
        with dest.open("xb") as stream:
            stream.write(encode(obj))
    print(verify(dest))


if __name__ == "__main__":
    main(sys.argv[1:])
