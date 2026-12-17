#!/usr/bin/env python3
"""Probe a bounded batch of certificates with a project's registered, side-effect-free verifier."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import xfactor
from integrations import attribution


MAX_CANDIDATES = 16


def candidates(packet, objective):
    if (packet.keys() not in ({"objective", "input"}, {"objective", "input", "bound_verifier_sha256"})
            or packet["objective"] != objective or not objective.strip()):
        raise ValueError("probe requires the exact configured objective")
    query = packet["input"]
    if not isinstance(query, dict) or query.keys() != {"candidates"}:
        raise ValueError("input must contain only candidates")
    items = query["candidates"]
    if not isinstance(items, list) or not 1 <= len(items) <= MAX_CANDIDATES:
        raise ValueError(f"supply 1 to {MAX_CANDIDATES} candidates")
    names = set()
    for item in items:
        if not isinstance(item, dict) or item.keys() != {"id", "certificate"} or item["certificate"] is None:
            raise ValueError("each candidate requires only id and a non-null certificate")
        name = item["id"]
        if (not isinstance(name, str) or not 1 <= len(name) <= 64 or not name.isprintable()
                or name.strip() != name or name in names):
            raise ValueError("candidate IDs must be distinct printable names of 1 to 64 characters")
        names.add(name)
        # Python's JSON reader can turn a finite exponent into floating-point infinity.
        xfactor.canonical_json(item["certificate"])
    return items


def summarize(items, checks):
    groups = []
    group_indexes = {}
    results = []
    for item, check in zip(items, checks):
        row = {"id": item["id"], "status": check["status"], "detail": check["detail"]}
        for field in ("verified_claim", "verifier_scope"):
            if field in check:
                row[field] = check[field]
        results.append(row)
        metric = xfactor.checked_metric(check)
        if "feasible" in check and type(check["feasible"]) is not bool:
            raise ValueError("a verifier's optional feasible field must be boolean")
        if "feasible" in check:
            row["feasible"] = check["feasible"]
        extras = {k: v for k, v in check.items() if k not in {
            "status", "detail", "verified_claim", "verifier_scope", "feasible", "assumptions",
            "progress_metric", "evidence_sha256"}}
        if extras:
            row["feedback"] = extras
        if check.get("feasible") is False and metric is not None:
            raise ValueError("verifier marked a measured candidate infeasible")
        if metric is None:
            row["measurement"] = "infeasible" if check.get("feasible") is False else "unmeasured"
            if "assumptions" in check:
                row["assumptions"] = check["assumptions"]
            continue
        basis = {key: metric[key] for key in ("name", "scope", "direction")}
        basis.update(conditional=check["status"] == "conditional", assumptions=check.get("assumptions"))
        if basis["conditional"]:
            basis["recorded_detail"] = check["detail"]
        kind = metric.get("integer_bound")
        if kind:
            basis["integer_bound"] = kind
        key = xfactor.canonical_json([basis, check.get("evidence_sha256")])
        if key not in group_indexes:
            group_indexes[key] = len(groups)
            groups.append(dict(basis, best_id=item["id"], best_value=metric["value"]))
        index = group_indexes[key]
        group = groups[index]
        value = attribution.strength(metric["value"], kind)
        best = attribution.strength(group["best_value"], kind)
        if (value < best if metric["direction"] == "min" else value > best):
            group.update(best_id=item["id"], best_value=metric["value"])
        row.update(measurement="measured", group=index, value=metric["value"])
        if kind:
            group["effective_value"] = attribution.strength(group["best_value"], kind)
            row["effective_value"] = value
    return {"groups": groups, "results": results}


def probe(config_path, goal_path, packet, *, standalone=False):
    objective = goal_path.read_bytes().decode("utf-8")
    items = candidates(packet, objective)
    cfg, cwd = xfactor.configuration(config_path)
    state = {"config": cfg, "cwd": cwd, "objective": objective}
    if not cfg.get("verifier"):
        raise ValueError("configure a trusted verifier")
    binding = xfactor.verifier_identity_sha256(state)
    if "bound_verifier_sha256" in packet and packet["bound_verifier_sha256"] != binding:
        raise ValueError("the probe configuration differs from the run's equipped verifier; align the config or equip the intended verifier")
    root = xfactor.verification_root(state)
    files = xfactor.lineage.all_files(cfg)
    initial = xfactor.evidence_snapshot(root, files)
    if not initial:
        raise ValueError("register the checker and its inputs in evidence_files")
    if "bound_verifier_sha256" not in packet and not standalone:
        raise ValueError("enable bind_verifier on the registered capability, or pass --standalone for a native snapshot")
    checks = []
    for item in items:
        response = {"request_id": "probe-" + item["id"], "strategy": "Check this exploratory certificate.",
                    "claim": objective, "sources": [], "certificate": item["certificate"]}
        check = xfactor.verify(state, response)
        selected = xfactor.lineage.files(cfg, response)
        if check["evidence_sha256"] != {name: initial[name] for name in selected}:
            raise ValueError("registered evidence changed during the batch")
        checks.append(check)
    if (xfactor.evidence_snapshot(root, files) != initial or goal_path.read_bytes() != objective.encode("utf-8")
            or not xfactor.same_json(xfactor.read(config_path), cfg)):
        raise ValueError("the objective, checker configuration or registered evidence changed during the batch")
    result = {"basis": "Recorded exploratory snapshot", **summarize(items, checks)}
    result["objective_sha256"] = hashlib.sha256(objective.encode("utf-8")).hexdigest()
    result["evidence_sha256"] = initial
    result["verifier_sha256"] = binding
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--goal-file", type=Path, required=True)
    parser.add_argument("--standalone", action="store_true", help="Allow a native snapshot outside an equipped run")
    args = parser.parse_args()
    try:
        packet = xfactor.parse(sys.stdin.buffer.read(xfactor.LIMIT + 1))
        result = probe(args.config, args.goal_file, packet, standalone=args.standalone)
        output = json.dumps(result, separators=(",", ":"), allow_nan=False)
        if len(output) + 1 > xfactor.LIMIT:
            raise ValueError("probe feedback exceeds 1 MiB; use a smaller batch")
    except (ValueError, RecursionError) as exc:
        print(json.dumps({"research_failure": str(exc)[:800]}))
        return 1
    except (KeyError, TypeError, OSError, subprocess.SubprocessError):
        print(json.dumps({"research_failure": "Unable to read the registered inputs or execute the configured verifier."}))
        return 1
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
