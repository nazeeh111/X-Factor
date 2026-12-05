"""Replay recorded scientific work to time the native CLI paths; no model is called."""
import argparse
import hashlib
import json
import platform
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parents[1]
ARCHIVE = HERE / "records/native"
MODES = ("preconfigured", "equip_then_submit", "equip_with_next")


def run(mode, desk, engine):
    config = desk / "checker.json"
    for source in (HERE / "common/BRIEF.md", ARCHIVE / "final/solve.py", ARCHIVE / "final/report.md",
                   ARCHIVE / "check.py", ARCHIVE / "checker.json"):
        shutil.copyfile(source, desk / source.name)
    calls = 0

    def native(*args, response=None):
        nonlocal calls
        calls += 1
        result = subprocess.run(args, cwd=desk, input=json.dumps(response) if response else None,
                                text=True, capture_output=True, check=True)
        return json.loads(result.stdout)

    def solve(phase):
        subprocess.run([sys.executable, "solve.py"], cwd=desk, check=True)
        name = phase + ".json"
        data = (desk / name).read_bytes()
        if data != (ARCHIVE / phase / name).read_bytes():
            raise ValueError(f"{mode}: {name} differs from the sealed scientific result")
        return json.loads(data)

    start = time.perf_counter()
    launch = [engine / "research", "--native", "--goal-file", "BRIEF.md", "--run", "run",
              "--steps", "2", "--learning", "off", "--knowledge", "isolated"]
    if mode == "preconfigured":
        launch.extend(["--config", config])
    packet = native(*launch)
    initial = solve("initial")
    core = [sys.executable, engine / "xfactor.py"]
    reason = {"status": "not_applicable", "detail": "The two supplied records define the finite search."}
    intake = {"phase": "intake", "scope": "The commissioning record before the service correction.", "sources": [],
              "coverage": {area: reason for area in ("literature", "status", "overlap")}}
    packet = native(*core, "submit", "run", "-", "--next",
                    response=dict(request_id=packet["request_id"], strategy="Enumerate the keyed plate.",
                                  claim="The initial record admits four arrangements.", research_check=intake))
    shutil.copyfile(HERE / "custodian/SERVICE.md", desk / "SERVICE.md")
    final = solve("final")
    if mode == "equip_then_submit":
        native(*core, "equip", "run", "--config", config)
        packet = native(*core, "next", "run")
    elif mode == "equip_with_next":
        packet = native(*core, "equip", "run", "--config", config, "--next")
    checker = ["--config", config] if mode == "prototype" else []
    terminal = native(*core, "submit", "run", "-", "--next", *checker,
                      response=dict(request_id=packet["request_id"], strategy="Enumerate the corrected record.",
                                    claim="Three corrected plates remain and measurement T separates them.",
                                    certificate={"initial": initial, "final": final}))
    elapsed = time.perf_counter() - start
    receipt = terminal["latest"]
    required = json.loads(config.read_bytes())["evidence_files"]
    inputs = {name: hashlib.sha256((desk / name).read_bytes()).hexdigest() for name in required}
    historical = json.loads((ARCHIVE / "checker-bindings.json").read_bytes())["history"]
    candidate = json.dumps({"initial": initial, "final": final}, sort_keys=True, separators=(",", ":")).encode()
    candidate_hash = hashlib.sha256(candidate).hexdigest()
    if (any(row["candidate_sha256"] != candidate_hash for row in historical[1:])
            or historical[-1]["evidence_sha256"] != inputs):
        raise ValueError("The sealed candidate or checker inputs differ from the historical binding")
    if (terminal["status"] != "verified" or terminal["completed"] != 2 or receipt.get("verifier_scope") == "claim"
            or receipt.get("evidence_sha256") != inputs or not receipt.get("verified_claim")):
        raise ValueError(f"{mode}: the full scientific result did not verify")
    return {"seconds": round(elapsed, 4), "native_cli_calls": calls, "completed_rounds": terminal["completed"],
            "checked_statement": receipt["verified_claim"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--engine", type=Path, default=ENGINE, help="Runtime checkout to exercise")
    parser.add_argument("--prototype", action="store_true", help="Replay the historical submit-with-config prototype")
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    engine = args.engine.resolve()
    modes = (*MODES[:2], "prototype") if args.prototype else MODES
    results = {mode: [] for mode in modes}
    for i in range(args.repeats):
        shift = i % len(modes)
        for mode in (*modes[shift:], *modes[:shift]):
            with tempfile.TemporaryDirectory() as temp:
                results[mode].append(run(mode, Path(temp), engine))
    claims = {row.pop("checked_statement") for rows in results.values() for row in rows}
    if len(claims) != 1:
        raise ValueError("The checker statements differ across modes")
    print(json.dumps({"python": platform.python_version(), "machine": platform.machine(),
                      "engine_sha256": hashlib.sha256((engine / "xfactor.py").read_bytes()).hexdigest(),
                      "verified_claim": claims.pop(), "runs": results, "median_seconds": {
        mode: statistics.median(row["seconds"] for row in rows) for mode, rows in results.items()
    }}, indent=2))


if __name__ == "__main__":
    main()
