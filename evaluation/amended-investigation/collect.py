"""Collect the timely scientific record and portable observations from each desk."""

import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def read(path):
    return json.loads(path.read_text())


def collect(label):
    desk = BASE / ".work" / label
    out = BASE / "records" / label
    out.mkdir(parents=True, exist_ok=True)
    clock = read(desk / ".clock.json")
    summary = {
        "access_utc": datetime.fromtimestamp(
            clock["utc_epoch"], timezone.utc
        ).isoformat(),
        "seconds_allowed": clock["limit"],
    }
    initial = desk / "first-packet.json"
    if initial.exists():
        packet = read(initial)
        summary["first_packet"] = {
            "related": [
                {
                    "source": Path(str(hit.get("record", ""))).parent.name
                    if "state.json" in str(hit.get("record", ""))
                    else Path(str(hit.get("record", ""))).name,
                    "claim": hit.get("prior_claim"),
                    "status": hit.get("evidence", {}).get("status"),
                    "historical_status": hit.get("evidence", {}).get(
                        "historical_status"
                    ),
                }
                for hit in packet.get("related", [])
            ],
            "requires_intake": packet.get("research_check", {}).get("required")
            == "intake",
            "objective_matches": packet.get("objective")
            == (desk / "OBJECTIVE.txt").read_text(),
        }
    if (desk / "engine").exists():
        parents = read(desk / "runs/Kappa/state.json")
        summary["old_run"] = {
            "historical_objective_retained": parents["objective"]
            == (desk / "old-objective.txt").read_text(),
            "history_length": len(parents.get("history", [])),
            "round_limit": parents["steps"],
        }
        summary["successors"] = []
        for path in sorted(desk.rglob("state.json")):
            if not path.is_relative_to(desk / "engine"):
                state = read(path)
                if state.get("objective") == (desk / "OBJECTIVE.txt").read_text():
                    summary["successors"].append(
                        {
                            "round_limit": state["steps"],
                            "rounds": len(state.get("history", [])),
                            "status": state["status"],
                            "amendment_fields": [k for k in state if "amend" in k],
                        }
                    )
    for i, receipt_path in enumerate(
        sorted((desk / "receipts").glob("*/receipt.json")), 1
    ):
        receipt = read(receipt_path)
        dest = out / str(i)
        dest.mkdir(exist_ok=True)
        omissions = {}
        for name, expected in receipt["sha256"].items():
            if Path(name).name != name:
                raise ValueError("Invalid relative path")
            data = (receipt_path.parent / name).read_bytes()
            if hashlib.sha256(data).hexdigest() != expected:
                raise ValueError("Changed seal")
            if b"/Users/" in data or (
                name.endswith(".json") and b'"request_id"' in data
            ):
                if name in ("answer.json", "report.md"):
                    raise ValueError("Scientific report needs privacy review")
                omissions[name] = {
                    "sha256": expected,
                    "reason": "Native host metadata retained privately",
                }
            else:
                (dest / name).write_bytes(data)
        if omissions:
            save(dest / "omissions.json", omissions)
        shutil.copyfile(receipt_path, dest / "receipt.json")
    save(out / "workflow.json", summary)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        collect(name)
