"""Replay the noisy-checker control and verify the scientific decisions recorded for both arms."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def read_json(path):
    return json.loads(path.read_text())


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cli(engine, command, *args, reply=None):
    try:
        result = subprocess.run(
            [sys.executable, "-B", str(engine), command, *map(str, args)],
            input=json.dumps(reply) if reply is not None else None,
            capture_output=True, text=True, check=True, timeout=30,
        )
    except subprocess.CalledProcessError as error:
        raise SystemExit(f"{engine.name} {command}: {error.stderr.strip()}") from error
    if command == "report":
        return result.stdout
    if result.stdout.strip():
        return json.loads(result.stdout)
    return None


def submit(engine, run, packet, reply):
    return cli(engine, "submit", run, "-", reply=dict(reply, request_id=packet["request_id"]))


def pinned_runtime(baseline, directory, commit, files, option):
    if baseline is None:
        try:
            archive = subprocess.check_output(
                ["git", "archive", commit, *files], cwd=REPO,
                stderr=subprocess.PIPE,
            )
        except (FileNotFoundError, subprocess.CalledProcessError) as error:
            raise SystemExit(f"Commit {commit} is unavailable. Supply {option} CHECKOUT.") from error
        with tarfile.open(fileobj=io.BytesIO(archive)) as source:
            for name in files:
                target = directory / name
                target.parent.mkdir(parents=True, exist_ok=True)
                with source.extractfile(name) as member:
                    target.write_bytes(member.read())
        baseline = directory
    for name, expected in files.items():
        path = baseline / name
        require(path.is_file() and sha256(path) == expected, f"Runtime mismatch for {commit}: {name}")
    return baseline / "xfactor.py"


def without_evidence(check):
    return {key: value for key, value in check.items() if key != "evidence_sha256"}


def benchmark_submission(certificate, tool_call=None):
    submission = {
        "strategy": "Replay the published calibration control.",
        "claim": "Check the recorded calibration candidate.",
        "certificate": certificate,
        "sources": [],
        "next_action": "Read the independent checker result.",
    }
    if tool_call:
        submission["tool_call"] = tool_call
    return submission


def seed(engine, run, receipt):
    cli(engine, "start", "--run", run, "--config", HERE / "config.json", "--goal-file",
        HERE / "objective.txt", "--steps", len(receipt["seed"]) + receipt["native_round_budget"])
    for round_ in receipt["seed"]:
        check = submit(engine, run, cli(engine, "next", run), benchmark_submission({"gains": round_["gains"]}))
        require(without_evidence(check) == round_["check"], "Seed finding changed.")
        require(check["evidence_sha256"] == receipt["fixture_sha256"], "Seed evidence changed.")
    checkpoint = read_json(run / "state.json")
    require(checkpoint["pending"] is None, "Seed has a pending request.")


def check_packets(packets, receipt):
    released, candidate = (packets[arm] for arm in ("released", "candidate"))
    differences = sorted(key for key in released.keys() | candidate.keys()
                         if released.get(key) != candidate.get(key))
    require(differences == ["guidance", "reframe"], f"Unexpected packet differences: {differences}")
    old, new = (attempt["check"] for attempt in released["previous"])
    require(old["detail"] != new["detail"], "The noisy details must differ.")
    unchanged = {key: value for key, value in old.items() if key != "detail"}
    require(unchanged == {key: value for key, value in new.items() if key != "detail"},
            "The checked result changed.")
    for arm, packet in packets.items():
        result = receipt["arms"][arm]
        require(packet["remaining"] == receipt["native_round_budget"], f"{arm}: budget changed.")
        guidance_digest = hashlib.sha256(packet["guidance"].encode()).hexdigest()
        require(guidance_digest == result["guidance_sha256"], f"{arm}: packet guidance changed.")
        require(("reframe" in packet) == result["reframe"], f"{arm}: unexpected reframe.")
    require(candidate["reframe"]["objective"] == released["objective"], "The objective changed.")
    require(candidate["reframe"]["checked_scope"] == new["verified_claim"], "The scope changed.")
    return differences


def replay_arm(engine, run, packet, expected):
    tool = {"name": "calibration_exposure", "input": {"profile": expected["profile"]}}
    acquisition = submit(engine, run, packet, benchmark_submission({}, tool))
    require(acquisition.get("observation") == expected["observation"], "Exposure replay changed.")
    final = submit(engine, run, cli(engine, "next", run), benchmark_submission(expected["certificate"]))
    require(without_evidence(final) == expected["final_check"], "Closure replay changed.")
    status = cli(engine, "status", run)
    report = cli(engine, "report", run)
    require(status["status"] == "verified" and final["verified_claim"] in report,
            "Verified recovery is missing from the live report.")
    return {
        "reframe": "reframe" in packet,
        "profile": acquisition["observation"]["profile"],
        "reading": acquisition["observation"]["reading"],
        "verified_gains": expected["certificate"]["gains"],
        "fresh_rounds": 2,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, help="Path to a checkout of the released commit.")
    parser.add_argument("--evaluated", type=Path, help="Checkout of the historically evaluated candidate.")
    args = parser.parse_args()
    receipt = read_json(HERE / "receipts.json")
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        engines = {
            "released": pinned_runtime(args.baseline, directory / "released", receipt["released_commit"],
                                       receipt["released_runtime_sha256"], "--baseline"),
            "candidate": pinned_runtime(args.evaluated, directory / "evaluated", receipt["evaluated_commit"],
                                        receipt["evaluated_runtime_sha256"], "--evaluated"),
        }
        runs = {arm: directory / "runs" / arm for arm in engines}
        seed(engines["released"], runs["released"], receipt)
        shutil.copytree(runs["released"], runs["candidate"])
        current_run = directory / "runs/current"
        shutil.copytree(runs["released"], current_run)
        packets = {arm: cli(engine, "next", runs[arm]) for arm, engine in engines.items()}
        differences = check_packets(packets, receipt)
        outcomes = {
            arm: replay_arm(engine, runs[arm], packets[arm], receipt["arms"][arm])
            for arm, engine in engines.items()
        }
        current_engine = REPO / "xfactor.py"
        current_packet = cli(current_engine, "next", current_run)
        changes = sorted(k for k in current_packet.keys() | packets["candidate"].keys()
                         if current_packet.get(k) != packets["candidate"].get(k))
        current = replay_arm(current_engine, current_run, current_packet, receipt["arms"]["candidate"])
        require(current == outcomes["candidate"], "Current runtime changed the recorded scientific outcome.")
        print(json.dumps({"packet_differences": differences, "matched_outcomes": outcomes,
                          "current_packet_changes": changes, "current_replay": current}, indent=2))


if __name__ == "__main__":
    main()
