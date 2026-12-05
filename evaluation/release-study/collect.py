"""Archive clock-sealed scientific output and portable run-level measurements."""

import hashlib
import json
import shutil
import sys
from pathlib import Path

from stage import BASE


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def collect(label):
    desk = BASE / ".work" / label
    out = BASE / "records" / label
    out.mkdir(parents=True, exist_ok=True)
    stamps = json.loads((desk / ".clock.json").read_text())
    save(
        out / "start.json", {"utc_epoch": stamps["utc_epoch"], "limit": stamps["limit"]}
    )
    for sequence, receipt in enumerate(
        sorted((desk / "receipts").glob("*/receipt.json")), 1
    ):
        target = out / str(sequence)
        target.mkdir(exist_ok=True)
        record = json.loads(receipt.read_text())
        omissions = {}
        for name, wanted in record["sha256"].items():
            if Path(name).name != name:
                raise ValueError("receipt path escaped")
            data = (receipt.parent / name).read_bytes()
            if sha(data) != wanted:
                raise ValueError("changed sealed bytes")
            obj = json.loads(data) if name.endswith(".json") else None
            if isinstance(obj, dict) and "request_id" in obj and "instructions" in obj:
                omissions[name] = {
                    "sha256": wanted,
                    "reason": "Intermediate native host request packet; original digest retained.",
                }
                (target / name).unlink(missing_ok=True)
                continue
            (target / name).write_bytes(data)
        if omissions:
            save(target / "omissions.json", omissions)
        shutil.copyfile(receipt, target / "receipt.json")
    runtime = desk / ".runtime.json"
    if runtime.exists():
        witness = json.loads(runtime.read_text())
        engine = desk / "engine"
        changed = [
            name
            for name, expected in witness["sha256"].items()
            if sha((engine / name).read_bytes()) != expected
        ]
        if changed:
            raise ValueError(f"changed runtime files: {changed}")
        state = json.loads((desk / "run" / "state.json").read_text())
        mode = {
            "revision": witness["revision"],
            "runtime_manifest_sha256": sha(runtime.read_bytes()),
            "native_steps": state["steps"],
            "final_state": state["status"],
            "completed_native_rounds": len(state["history"]),
            "learning": state["learning"],
            "involvement": state.get("involvement", "autonomous"),
            "objective_identical_to_brief": state["objective"]
            == (desk / "BRIEF.md").read_text(),
        }
        save(out / "workflow.json", mode)
        path = BASE / "runtimes" / (witness["revision"] + ".json")
        path.parent.mkdir(exist_ok=True)
        shutil.copyfile(runtime, path)


if __name__ == "__main__":
    for label in sys.argv[1:]:
        collect(label)
