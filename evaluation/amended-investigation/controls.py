"""A fixed replay separates contextual retrieval from the timed investigator workflows."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from stage import BASE, OLD, ROOT, call, deploy, stage


def resolve_candidate():
    expected = json.loads((BASE / "dispatch.json").read_text())["revised"]
    for value in (expected["source"], "72dfa6b0f23b0a3ac03ebd0c7b23bfff54911e13"):
        result = subprocess.run(
            ["git", "rev-parse", "--verify", value + "^{tree}"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        if not result.returncode and result.stdout.strip() == expected["tree"]:
            return value
    raise ValueError(
        "Fetch the pinned candidate commit to replay the historical runtime"
    )


def capture(engine, desk, label, with_note, live):
    run = desk / "runs" / label
    args = ["start", (desk / "OBJECTIVE.txt").read_text(), "--run", run, "--steps", "3"]
    if live:
        config = desk / "research-config.json"
        config.write_text(json.dumps({"live_research": True}))
        args += ["--config", config]
    if with_note:
        args += ["--context-file", desk / "operator-note.txt"]
    call(engine, desk, *args)
    packet = call(engine, desk, "next", run)
    hits = [
        {
            "source": Path(h["record"]).parent.name,
            "claim": h["prior_claim"],
            "status": h.get("evidence", {}).get("status"),
        }
        for h in packet.get("related", [])
    ]
    return {
        "sources": hits,
        "current_objective_open": call(engine, desk, "status", run)["status"]
        == "active",
    }


def replay(current_only=False):
    parent = BASE / ".work"
    parent.mkdir(exist_ok=True)
    rows = {}
    versions = (
        [("followup", None)]
        if current_only
        else [("original", OLD), ("revised", resolve_candidate())]
    )
    for kind, revision in versions:
        with tempfile.TemporaryDirectory(dir=parent, ignore_cleanup_errors=True) as tmp:
            root = Path(tmp)
            label = str(root.relative_to(parent) / "desk")
            stage(label)
            desk = parent / label
            engine = ROOT if revision is None else root / "engine"
            if revision is not None:
                deploy(engine, revision)
            rows[kind] = {}
            source = desk / "archive/Ibis/record.json"
            original = source.read_bytes()
            for mode in ("scientific", "generic"):
                live = mode == "scientific"
                source.write_bytes(original)
                bare = capture(engine, desk, mode + "-bare", False, live)
                with_note = capture(engine, desk, mode + "-noted", True, live)
                source.write_bytes(original + b"\n")
                changed = capture(engine, desk, mode + "-stale", True, live)
                rows[kind][mode] = {
                    "objective_only": bare,
                    "with_operator_note": with_note,
                    "changed_diagnostic_bytes": changed,
                }
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record", action="store_true")
    ap.add_argument(
        "--current",
        action="store_true",
        help="Run the same six controls against the active checkout",
    )
    args = ap.parse_args()
    result = replay(args.current)
    path = BASE / (
        "followup-control.json" if args.current else "retrieval-control.json"
    )
    if args.record:
        path.write_text(json.dumps(result, indent=2) + "\n")
    elif json.loads(path.read_text()) != result:
        raise SystemExit("Retrieval replay differs from recorded observation")
    print(
        json.dumps(
            {
                a: {
                    m: {k: [h["source"] for h in v["sources"]] for k, v in t.items()}
                    for m, t in b.items()
                }
                for a, b in result.items()
            }
        )
    )
