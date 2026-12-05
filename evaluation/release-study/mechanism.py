"""Read the same native checkpoint with two versions of the manuscript exporter."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from stage import BASE, FROZEN, ROOT, deploy, deploy_snapshot

NOTE = "For publication, the cost of B to T was recorded in a different unit. Reconcile that entry first."


def call(root, command, *args, reply=None):
    result = subprocess.run(
        [sys.executable, "-B", str(root / command), *map(str, args)],
        check=True,
        text=True,
        capture_output=True,
        input=json.dumps(reply) if reply is not None else None,
    )
    return json.loads(result.stdout) if result.stdout.strip() else None


def run(base, revised):
    frozen = base / "frozen"
    deploy(frozen, FROZEN)
    for name in ("check.py", "objective.txt", "network.json"):
        (base / name).write_bytes(
            subprocess.check_output(
                ["git", "show", f"{FROZEN}:examples/plug-in/{name}"], cwd=ROOT
            )
        )
    config = {
        "verifier": [sys.executable, "check.py"],
        "verifier_scope": "claim",
        "evidence_files": ["objective.txt", "network.json", "check.py"],
    }
    config_path = base / "config.json"
    config_path.write_text(json.dumps(config))
    state = base / "run"
    call(
        frozen,
        "xfactor.py",
        "start",
        "--run",
        state,
        "--config",
        config_path,
        "--goal-file",
        base / "objective.txt",
    )
    packet = call(frozen, "xfactor.py", "next", state)
    controls = json.loads(
        subprocess.check_output(
            ["git", "show", f"{FROZEN}:examples/plug-in/controls.json"], cwd=ROOT
        )
    )
    call(
        frozen,
        "xfactor.py",
        "submit",
        state,
        "-",
        reply={
            "request_id": packet["request_id"],
            "claim": "Distance",
            "strategy": "Check a path and a potential function",
            "certificate": controls["cases"][0]["certificate"],
        },
    )
    results = {}

    def observe(label):
        results[label] = {}
        for name, engine in [("frozen", frozen), ("revised", revised)]:
            export = call(engine, "integrations/manuscript.py", state)
            result = export["primary"]
            results[label][name] = {
                "statement": result["statement"],
                "evidence_status": result["evidence_status"],
                "later_context_marked": bool(result.get("later_researcher_context")),
                "note_text_in_export": NOTE in json.dumps(export),
            }

    observe("checked")
    call(frozen, "xfactor.py", "context", state, NOTE)
    observe("later_note")
    source = base / "network.json"
    source.write_bytes(source.read_bytes() + b"\n")
    observe("changed_registered_bytes")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--candidate",
        type=Path,
        help="Compare a different engine instead of the sealed runtime",
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    work = BASE / ".work"
    work.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work, ignore_cleanup_errors=True) as tmp:
        base = Path(tmp)
        if args.candidate:
            revised = args.candidate.resolve()
        else:
            revised = base / "revised"
            deploy_snapshot(revised)
        outcomes = run(base, revised)
    rendered = json.dumps(outcomes, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    else:
        expected = BASE / "mechanism-results.json"
        if (
            not args.candidate
            and expected.exists()
            and json.loads(expected.read_text()) != outcomes
        ):
            raise SystemExit("Mechanism result differs from the published observation")
        print(rendered, end="")
