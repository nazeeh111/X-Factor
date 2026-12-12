"""Create the one-time commitment or compare all bytes against it."""
import hashlib
import json
import sys
import time
from pathlib import Path

import tasks

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT.parents[1] / "evaluation" / "replication" / "freeze.json"
VERSION = "1.0.0"
DISCIPLINES = {"R01": "mathematics", "R02": "physical science", "R03": "engineering"}
BUNDLE = ["inputs.json", "truth.json", "reference.py", "independent.py", "tasks.py", "selftest.py",
          "seal.py", "PROVENANCE.md", "RUBRIC.md", "controls.json", "costs.json"]
PACKETS = [f"{name}.{stage}.txt" for name in DISCIPLINES for stage in (1, 2)]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def commitment(timestamp):
    paths = sorted(BUNDLE + PACKETS)
    if any((ROOT / name).is_symlink() for name in paths):
        raise ValueError("sealed artifacts must be regular files")
    digests = {name: sha((ROOT / name).read_bytes()) for name in paths}
    canonical = json.dumps(digests, separators=(",", ":"), sort_keys=True).encode("utf8")
    cases = {}
    for task in tasks.ids():
        cases[task] = {
            "discipline": DISCIPLINES[task],
            "initial_sha256": sha(tasks.packet(task, 1).encode("utf8")),
            "delta_sha256": sha(tasks.packet(task, 2).encode("utf8")),
            "science_points_in_check_order": list(tasks.WEIGHTS[task]),
        }
    return {
        "version": VERSION,
        "frozen_utc": timestamp,
        "study": ["X-DiscoveryBench", "X-HarnessBench"],
        "design": {
            "scope": "Three bounded investigations with independent computational cross-checks.",
            "release": "Seal stage 1 before releasing the correction to a fresh successor. Withhold grading and private materials until all submissions close.",
            "comparison": "Match task bytes, tools, model, reasoning setting, one worker and prespecified budgets across arms within a block.",
            "score_stage_1": "Scientific points divided by 100.",
            "score_stage_2": "Scientific points times 0.008 plus 0.05 per correct audit action backed by the corresponding revised result.",
            "audit_entries": 4,
            "completion": "Every applicable check passes. Missing answers score zero.",
            "answer": "One JSON object, unique keys, integer numeric literals, at most 32768 UTF-8 bytes.",
            "exposure": "Retire exposed instances from future blind comparisons.",
        },
        "tasks": cases,
        "artifacts_sha256": digests,
        "bundle_sha256": sha(canonical),
        "bundle_encoding": "UTF-8 JSON of artifacts_sha256 with sorted keys, compact separators and no newline. Artifact digests cover raw bytes.",
    }


def serialize(obj):
    return (json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=True) + "\n").encode("utf8")


def check(path):
    raw = path.read_bytes()
    expected = commitment(json.loads(raw)["frozen_utc"])
    if raw != serialize(expected):
        raise SystemExit("FAIL. The manifest and artifact bytes do not agree.")
    print("Verified", VERSION, "manifest SHA-256", sha(raw), "bundle SHA-256", expected["bundle_sha256"])


def main(args):
    if args == ["--freeze"]:
        if PUBLIC.exists():
            raise SystemExit("Existing commitment left untouched.")
        names = {p.name for p in ROOT.iterdir() if p.is_file()}
        if names != set(BUNDLE + PACKETS):
            raise SystemExit("Unexpected file inventory.")
        report = json.loads((ROOT / "controls.json").read_bytes())["cases"]
        if set(report) != {n[:-4] for n in PACKETS} or any(
                r["reference"] != 1.0 or r["independent"] != 1.0 for r in report.values()):
            raise SystemExit("Missing control results.")
        contents = commitment(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        with PUBLIC.open("xb") as stream:
            stream.write(serialize(contents))
        check(PUBLIC)
    elif args == ["--verify"]:
        check(PUBLIC)
    elif len(args) == 2 and args[0] == "--verify":
        check(Path(args[1]))
    else:
        raise SystemExit("usage: seal.py --verify [MANIFEST] | --freeze")


if __name__ == "__main__":
    main(sys.argv[1:])
