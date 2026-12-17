"""Compare native recovery of conditional freight results against the released runtime."""
import argparse
import json
from pathlib import Path
import shutil
from statistics import median
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PUBLIC_BASE = "42bd2ce476f36f247bdcaf838967089a76c786eb"
LOCAL_BASE = "21c4036"
QUESTION = "Find the cheapest feasible freight crossing under each tariff."
SCHEDULES = [
    {"west": 3, "east": 4, "water": 8, "tariff": "winter"},
    {"west": 5, "east": 8, "water": 11, "tariff": "spring"},
    {"west": 2, "east": 5, "water": 12, "tariff": "summer"},
]


def direct(run, schedule):
    # Read the source record once. Independently price each supported path from the edge table.
    state = json.loads((run / "state.json").read_bytes())
    disputed = {n.get("applies_to_attempt") for n in state.get("user_context", [])}
    groups = {}
    for number, entry in enumerate(state["history"], 1):
        witness = entry["response"].get("certificate") or {}
        if number in disputed or witness.get("route") not in ("bridge", "ferry"):
            continue
        permit = witness["permit"]
        edges = schedule["west"] + schedule["east"] if witness["route"] == "bridge" else schedule["water"]
        cost = edges - {"voucher": 5, "standard": 0, "bonded": 2}[permit]
        groups[permit] = min(groups.get(permit, (cost, number)), (cost, number))
    return groups


def trial(runtime, producer, folder, rounds):
    folder.mkdir()
    run = folder / "run"
    cfg = folder / "config.json"
    cfg.write_text(json.dumps(dict(verifier=[sys.executable, "check.py"], evidence_files=["check.py", "tolls.json"])))
    shutil.copy(HERE / "check.py", folder)
    tolls = folder / "tolls.json"
    tolls.write_text(json.dumps(SCHEDULES[0]))

    def cli(program, *args, payload=None, engine=None):
        proc = subprocess.run([sys.executable, (engine or runtime) / program, *map(str, args)], cwd=folder,
                              input=json.dumps(payload) if payload else None, text=True, capture_output=True, timeout=15)
        if proc.returncode:
            raise RuntimeError(proc.stderr)
        return json.loads(proc.stdout)

    def packet():
        return cli("research", "--resume", run)

    def submit(current, fields, engine=None):
        response = dict(request_id=current["request_id"], claim="Inspect crossing.", strategy="Enumerate the network.", **fields)
        return cli("xfactor.py", "submit", run, "-", "--next", payload=response, engine=engine)

    def recall(current, **query):
        tool = current["recorded_attempts"]["tool"]
        current = submit(current, {"tool_call": {"name": tool, "input": query}})
        return current, current["previous"][-1]["check"]["observation"]

    def sample():
        times = []
        for _ in range(5):
            start = time.perf_counter()
            page = packet()
            times.append((time.perf_counter() - start) * 1000)
        state = json.loads((run / "state.json").read_bytes())
        def wire_size(value):
            return len(json.dumps(value, separators=(",", ":")).encode())
        return {"median_ms": round(median(times), 2), "packet_bytes": wire_size(page),
                "full_history_bytes": wire_size(state["history"]), "attempts": len(state["history"])}

    def core_receipt(current):
        rank = current.get("checked_progress")
        return None if not rank else {"best": rank["best"], "comparison": rank["relationship"]}

    # Each reader resumes older native state. Both source and target branches run the actual checker.
    page = cli("research", "--native", QUESTION, "--steps", rounds + 20, "--config", cfg, "--run", run,
               "--involvement", "autonomous", engine=producer)
    for permit in ("voucher", "standard"):
        page = submit(page, {"certificate": {"route": "bridge", "permit": permit}}, producer)
    first = packet()
    results = {"unqualified_comparison": core_receipt(first), "direct_winter": direct(run, SCHEDULES[0])}
    for permit in ("standard", "bonded", "voucher"):
        page = submit(packet(), {"certificate": {"route": "ferry", "permit": permit, "structured": True}})
    results["short_resume"] = sample()
    for index in range(rounds):
        page = submit(page, {"certificate": {"route": f"closed spur {index}", "permit": "standard"}})
    results["long_resume"] = sample()
    page = packet()
    leads = page["earlier_evidence_to_revalidate"]
    results["retained_permits"] = sorted(row["assumptions"]["permit"] for row in leads if "assumptions" in row)
    page = cli("research", "--resume", run, "--context-attempt", 5, "--context", "The ferry voucher expired.")
    results["disputed_retained"] = any(row["attempt"] == 5 for row in page["earlier_evidence_to_revalidate"])
    tolls.write_text(json.dumps(SCHEDULES[1]))
    stale = packet()
    results["stale_recheck_attempt"] = stale["recheck_candidate"]["historical_best"]["attempt"]
    results["direct_spring"] = direct(run, SCHEDULES[1])
    cli("xfactor.py", "recheck", run, "--attempt", 4)
    page = packet()
    results["spring_best"] = core_receipt(page)
    page, certificate = recall(page, record="certificate", attempt=4, page=1)
    results["certificate_premise"] = certificate["effective_check"].get("assumptions")
    page, catalog = recall(page, records_page=1, search="bonded spring")
    results["found_by_premise"] = [row["attempt"] for row in catalog["records"]]
    page, disputed = recall(page, record="certificate", attempt=5, page=1)
    results["disputed_on_read"] = disputed.get("later_researcher_context", False)
    # After a second drift the attempt has three separate records: original, last recheck, effective.
    tolls.write_text(json.dumps(SCHEDULES[2]))
    page, response = recall(packet(), record="attempt", attempt=4, page=1)
    record = json.loads(response["json_text"])
    results["original_premise"] = record["recorded_check"].get("assumptions")
    results["last_checked_premise"] = record.get("last_recorded_check", {}).get("assumptions")
    results["effective_after_drift"] = record["effective_check"]["status"]
    def transfer(target):
        peer = cli("research", "--native", "--run", folder / target,
                   "Find a feasible freight crossing under a new tariff.")
        return [{"attempt": row["attempt"], "status": row["evidence"]["status"],
                 "assumptions": row["evidence"].get("assumptions"),
                 "recorded_detail": row["evidence"].get("recorded_detail")}
                for row in peer["related"]]

    # Preserve the original observation after drift. Then check that a fresh
    # investigation can recover both prose-only and structured premises once
    # selected witnesses have been checked against the new summer schedule.
    results["peer_transfer"] = transfer("peer")
    for number in (1, 2, 4, 5):
        cli("xfactor.py", "recheck", run, "--attempt", number)
    results["summer_transfer"] = transfer("after-rechecks")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", type=int, default=96)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--baseline-root", type=Path, help="Released checkout containing the research launcher")
    mode.add_argument("--candidate-only", action="store_true", help="Run direct-oracle controls without Git history")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.rounds < 5:
        parser.error("Use at least five intervening checks to leave the recent history window.")
    validation = ROOT / ".validation"
    validation.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=validation, prefix="conditional-history-", ignore_cleanup_errors=True) as work:
        folder = Path(work)
        result = {"intervening_checks": args.rounds}
        producer = ROOT
        if not args.candidate_only:
            if args.baseline_root:
                producer = args.baseline_root.resolve()
                if not (producer / "research").is_file():
                    parser.error("--baseline-root must contain the released research launcher")
                result["baseline_revision"] = "supplied checkout"
            else:
                available = subprocess.run(["git", "cat-file", "-e", PUBLIC_BASE], cwd=ROOT, stderr=subprocess.DEVNULL)
                revision = PUBLIC_BASE if available.returncode == 0 else LOCAL_BASE
                producer = folder / "release"
                producer.mkdir()
                archive = subprocess.run(["git", "archive", revision, "research", "xfactor.py", "research_policy.py",
                                          "integrations", "catalog"], cwd=ROOT, capture_output=True)
                if archive.returncode:
                    parser.error("Provide --baseline-root or use --candidate-only in a shallow checkout.")
                subprocess.run(["tar", "-xf", "-", "-C", str(producer)], input=archive.stdout, check=True)
                result["baseline_revision"] = revision
            result["baseline"] = trial(producer, producer, folder / "old", args.rounds)
            assert result["baseline"]["unqualified_comparison"]["comparison"] == "worse_than_best"
        result["candidate"] = trial(ROOT, producer, folder / "new", args.rounds)
    candidate = result["candidate"]
    assert candidate["direct_winter"] == {"voucher": (2, 1), "standard": (7, 2)}
    assert candidate["unqualified_comparison"] is None
    assert candidate["retained_permits"] == ["bonded", "standard", "voucher"]
    assert not candidate["disputed_retained"] and candidate["disputed_on_read"]
    assert candidate["stale_recheck_attempt"] == 4
    assert tuple(candidate["direct_spring"]["bonded"]) == (9, 4)
    assert candidate["spring_best"]["best"] == {"value": 9, "attempt": 4}
    assert candidate["found_by_premise"] == [4]
    assert candidate["original_premise"] == {"permit": "bonded", "tariff": "winter"}
    assert candidate["certificate_premise"] == candidate["last_checked_premise"] == {"permit": "bonded", "tariff": "spring"}
    assert candidate["effective_after_drift"] == "unresolved"
    assert candidate["peer_transfer"] == [], "Stale local conclusions escaped after drift"
    peers = candidate["summer_transfer"]
    assert {r["attempt"] for r in peers} == {1, 2, 4}
    assert all(r["status"] == "unresolved" for r in peers)
    assert next(r for r in peers if r["attempt"] == 4)["assumptions"] == {"tariff": "summer", "permit": "bonded"}
    incomplete = [r for r in peers if r["assumptions"] is None]
    assert {r["attempt"] for r in incomplete} == {1, 2}
    assert all(r["recorded_detail"] and "permit" in r["recorded_detail"] for r in incomplete)
    rendered = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    print(rendered, end="")


if __name__ == "__main__":
    main()
