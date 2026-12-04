"""Start a timed study arm or seal a candidate from its working directory."""
import argparse
import hashlib
import json
from pathlib import Path
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    start = sub.add_parser("start")
    start.add_argument("--seconds", type=int, default=300, help="Wall-clock allowance for this session")
    sub.add_parser("time")
    publish = sub.add_parser("publish")
    publish.add_argument("candidate", type=Path)
    publish.add_argument("--report", type=Path)
    publish.add_argument("--artifact", type=Path, action="append", default=[],
                         help="Seal a supporting proof or replay source with this candidate")
    args = parser.parse_args()
    receipts = Path("receipts")
    clock = receipts / "start.json"
    if args.action == "start":
        if args.seconds <= 0:
            parser.error("a session needs a positive wall-clock allowance")
        receipts.mkdir(exist_ok=True)
        with clock.open("x") as stream:
            json.dump({"start_ns": time.monotonic_ns(), "unix_time": time.time(), "seconds": args.seconds}, stream)
    settings = json.loads(clock.read_text())
    elapsed = (time.monotonic_ns() - settings["start_ns"]) / 1e9
    remaining = settings["seconds"] - elapsed
    if args.action != "publish":
        print(f"{max(0, remaining):.1f} seconds remaining")
        return
    candidate = args.candidate.read_bytes()
    json.loads(candidate)
    report = args.report.read_bytes() if args.report else None
    artifacts = {}
    for path in args.artifact:
        if path.name in artifacts:
            parser.error("Supporting artifacts need distinct file names")
        artifacts[path.name] = path.read_bytes()
    elapsed = (time.monotonic_ns() - settings["start_ns"]) / 1e9
    if elapsed > settings["seconds"]:
        parser.exit(1, "Budget ended. Earlier submissions remain eligible.\n")
    entry = receipts / str(time.monotonic_ns())
    entry.mkdir()
    (entry / "candidate.json").write_bytes(candidate)
    if report is not None:
        (entry / "report.md").write_bytes(report)
    result = {"elapsed_seconds": round(elapsed, 6),
              "candidate_sha256": hashlib.sha256(candidate).hexdigest()}
    if report is not None:
        result["report_sha256"] = hashlib.sha256(report).hexdigest()
    if artifacts:
        archive = entry / "artifacts"
        archive.mkdir()
        result["artifact_sha256"] = {}
        for name, data in artifacts.items():
            (archive / name).write_bytes(data)
            result["artifact_sha256"][name] = hashlib.sha256(data).hexdigest()
    (entry / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
