"""Archive the two sealed desks. Copy only submission files and a portable native trace."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil

def utc(timestamp):
    return datetime.fromtimestamp(timestamp, timezone.utc).isoformat(timespec="milliseconds")


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def archive(desk, label, output):
    target = output / label
    target.mkdir(parents=True, exist_ok=True)
    stamps = {}
    for stage in ("initial", "final"):
        source = desk / "seals" / stage
        if not (source / "receipt.json").exists():
            continue
        shutil.copytree(source, target / stage, dirs_exist_ok=True)
        stamps[stage + "_seal_utc"] = utc((source / "receipt.json").stat().st_mtime)
    if (desk / "SERVICE.md").exists():
        stamps["service_released_utc"] = utc((desk / "SERVICE.md").stat().st_mtime)
    stamps["brief_sha256"] = hashlib.sha256((desk / "BRIEF.md").read_bytes()).hexdigest()
    stamps["service_sha256"] = hashlib.sha256((desk / "SERVICE.md").read_bytes()).hexdigest() if (desk / "SERVICE.md").exists() else None
    save(target / "delivery.json", stamps)
    if label == "native" and (desk / "run/state.json").exists():
        state = json.loads((desk / "run/state.json").read_text())
        for name in ("check.py", "checker.json"):
            if (desk / name).is_file():
                shutil.copy2(desk / name, target / name)
        entries = []
        for item in state["history"]:
            response, check = item["response"], item["check"]
            entries.append({"request_id": response["request_id"], "strategy": response.get("strategy"),
                            "claim": response.get("claim"), "status": check.get("status"),
                            "detail": check.get("detail"), "verified_claim": check.get("verified_claim"),
                            "completed": item.get("completed")})
        trace = {"runtime_commit": "21c403690ded79df4d5db6db8cf6526c9ed34748",
                 "objective_sha256": hashlib.sha256(state["objective"].encode()).hexdigest(),
                 "run_id": state["id"], "run_status": state["status"], "attempt_limit": state["steps"],
                 "history": entries}
        save(target / "native-trace.json", trace)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("direct_desk", type=Path)
    parser.add_argument("native_desk", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    archive(args.direct_desk, "direct", args.out)
    archive(args.native_desk, "native", args.out)
