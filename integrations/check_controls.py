#!/usr/bin/env python3
"""Test a trusted research verifier against declared control certificates."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import xfactor


def controls(document):
    if set(document) != {"cases"} or not isinstance(document["cases"], list) or not document["cases"]:
        raise ValueError("controls requires a nonempty cases list")
    names = set()
    required = {"name", "expected_status", "certificate"}
    for case in document["cases"]:
        if not isinstance(case, dict) or not required <= case.keys() <= required | {"expected_claim", "response"}:
            raise ValueError("each case requires name, expected_status and certificate")
        name = case["name"]
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("each case needs a distinct nonempty name")
        names.add(name)
        if not isinstance(case["expected_status"], str) or case["expected_status"] not in xfactor.STATUSES:
            raise ValueError(f"{name}: unknown expected_status")
        if "expected_claim" in case and (not isinstance(case["expected_claim"], str) or not case["expected_claim"].strip()):
            raise ValueError(f"{name}: expected_claim must be an exact nonempty checker statement")
        extra = case.get("response", {})
        if not isinstance(extra, dict) or {"certificate", "request_id"} & extra.keys():
            raise ValueError(f"{name}: response must be an object without certificate or request_id")
    return document["cases"]


def control_response(case, number, objective):
    return {"request_id": f"control-{number}", "strategy": "Check the supplied certificate.",
            "claim": objective, "sources": [], **case.get("response", {}), "certificate": case["certificate"]}


def matches(case, check):
    return (check["status"] == case["expected_status"] and
            ("expected_claim" not in case or check.get("verified_claim") == case["expected_claim"]))


def calibrate(state, check, filename, snapshot, deadline):
    """Calibrate verdicts and rejection diagnostics against the explicitly registered examples."""
    path = xfactor.verification_root(state) / filename
    with path.open("rb") as source:
        data = source.read(xfactor.LIMIT + 1)
    if len(data) > xfactor.LIMIT:
        raise ValueError("verifier_controls must fit within 1 MiB")
    if hashlib.sha256(data).hexdigest() != snapshot[filename]:
        raise ValueError("registered control suite changed during verification")
    cases = controls(xfactor.parse(data))
    if (len(cases) > 16 or not any(case["expected_status"] == "unresolved" for case in cases)
            or not any(case["expected_status"] != "unresolved" for case in cases)):
        raise ValueError("verifier_controls needs a positive and a negative case and at most 16 cases")
    result = {"file": filename, "passed": 0, "total": len(cases)}
    for number, case in enumerate(cases, 1):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise subprocess.TimeoutExpired(state["config"]["verifier"], state["config"].get("timeout", 60))
        bounded = dict(state, config=dict(state["config"], timeout=remaining))
        response = control_response(case, number, state["objective"])
        xfactor.lineage.files(state["config"], response)
        observed = xfactor.invoke(bounded, "verifier", {"objective": state["objective"], "response": response})
        if observed.get("status") not in xfactor.STATUSES or not isinstance(observed.get("detail"), str):
            raise ValueError("invalid verifier output on a registered control")
        if not matches(case, observed):
            result["failed_case"] = number
            label = case["name"][:180]
            return {"status": "unresolved", "detail": f"Verifier control {number} ({label}) disagreed "
                    "with its registered expectation. Inspect the checker and control before using this finding.",
                    "verifier_controls": result}
        result["passed"] += 1
    return dict(check, verifier_controls=result)


def evaluate(config, objective, cases):
    cfg, cwd = xfactor.configuration(config)
    state = dict(config=cfg, cwd=cwd, objective=objective)
    if not objective.strip():
        raise ValueError("the objective must contain text")
    argv = cfg.get("verifier")
    if not isinstance(argv, list) or not argv or not all(isinstance(arg, str) for arg in argv):
        raise ValueError("the config needs a trusted verifier command")
    root = xfactor.verification_root(state)
    files = xfactor.lineage.all_files(cfg)
    baseline = xfactor.evidence_snapshot(root, files)
    results = []
    report = {"objective_sha256": hashlib.sha256(objective.encode("utf-8")).hexdigest(),
              "evidence_status": "registered" if baseline else "unregistered",
              "evidence_sha256": baseline, "case_count": len(cases), "cases": results}
    for number, case in enumerate(cases, 1):
        response = control_response(case, number, objective)
        result = {"name": case["name"], "expected_status": case["expected_status"], "passed": False}
        if "expected_claim" in case:
            result["expected_claim"] = case["expected_claim"]
        results.append(result)
        try:
            check = xfactor.verify(state, response, apply_controls=False)
            result.update(actual_status=check["status"], detail=check["detail"])
            if "verified_claim" in check:
                result["verified_claim"] = check["verified_claim"]
            result["passed"] = matches(case, check)
            selected = xfactor.lineage.files(cfg, response)
            if files and (check["evidence_sha256"] != {name: baseline[name] for name in selected}
                          or xfactor.evidence_snapshot(root, files) != baseline):
                result["passed"] = False
                report["error"] = "registered evidence differs from the control suite snapshot"
                break
        except (KeyError, OSError, TypeError, ValueError, subprocess.SubprocessError) as exc:
            result.update(passed=False, error=str(exc))
            try:
                if xfactor.evidence_snapshot(root, files) != baseline:
                    raise ValueError("registered evidence changed during the control suite")
            except (OSError, ValueError) as drift:
                report["error"] = str(drift)
                break
    report["passed"] = len(results) == len(cases) and all(r["passed"] for r in results)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("--config", "--goal-file", "--controls"):
        parser.add_argument(option, required=True, type=Path)
    args = parser.parse_args()
    try:
        cases = controls(xfactor.read(args.controls))
        objective = args.goal_file.read_bytes().decode("utf-8")
        report = evaluate(args.config, objective, cases)
    except (KeyError, OSError, TypeError, ValueError) as exc:
        report = {"passed": False, "error": str(exc)}
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
