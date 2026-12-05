"""Allocate research rounds to an operator-authorized change of question."""

import argparse
import hashlib
from itertools import chain
import json
import os
from pathlib import Path

import xfactor
from integrations import involvement, knowledge


def bind_checker(config, objective):
    """An objective-level checker for an amendment must explicitly name that exact target."""
    if not config.get("verifier"):
        return
    if config.get("verifier_scope") == "objective" and config.get("verifier_objective") != objective:
        raise ValueError("For objective scope, set verifier_objective to the exact amended text.")
    config.setdefault("verifier_scope", "claim")


def sync_directory(folder):
    fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def prepare(source, parent, child_id, objective, config_path, rounds, additional):
    complete = len(parent["history"])
    reserved = (parent["status"] != "cancelled" and
                bool(parent["pending"] or involvement.waiting(parent) or (source / "response.json").exists()))
    available = max(0, parent["steps"] - complete - reserved)
    transferred = available if rounds is None else rounds
    if transferred > available or transferred + additional == 0:
        reservation = " An outstanding request keeps one round." if reserved else ""
        raise ValueError(f"{available} rounds are transferable.{reservation} Use --additional-rounds N to authorize more work.")
    config, cwd = xfactor.configuration(config_path)
    if config_path is None:
        config.update(request_brief=True, live_research=True, timeout=parent["config"].get("timeout", 60))
        cwd = parent["cwd"]
    knowledge.retain_grant(
        config, parent["config"], base=Path(cwd) if config_path is None else config_path.resolve().parent
    )
    if not xfactor.memory_enabled(parent):
        config.update(knowledge="isolated", memory=False)
        config.pop("knowledge_projects", None)
    bind_checker(config, objective)
    predecessor = {
        "run": str(source),
        "id": parent["id"],
        "after_attempt": complete,
        "objective_sha256": hashlib.sha256(parent["objective"].encode()).hexdigest(),
    }
    if parent["pending"]:
        predecessor["pending_request_id"] = parent["pending"]["request_id"]
    if decision := involvement.waiting(parent):
        predecessor["pending_decision_id"] = decision["id"]
    successor = {
        "objective": objective,
        "id": child_id,
        "cwd": cwd,
        "config": config,
        "status": "active",
        "history": [],
        "pending": None,
        "steps": transferred + additional,
        "amended_from": predecessor,
    }
    for field in ("learning", "involvement", "follow_up"):
        if field in parent:
            successor[field] = parent[field]
    return successor, transferred


def predecessor_finding(root, state):
    """Present a checked historical witness only across the operator's exact local amendment."""
    link = state.get("amended_from")
    if not isinstance(link, dict):
        return None
    try:
        source = Path(link["run"])
        child = root.resolve()
        if source.parent != child.parent or source.is_symlink() or source == child:
            return None
        parent = xfactor.restore_state(xfactor.read_record(source / "state.json"))
        key = hashlib.sha256(state["objective"].encode()).hexdigest()
        receipt = parent.get("amendments", {}).get(key, {})
        if (parent["id"] != link["id"] or receipt.get("id") != state["id"] or receipt.get("run") != str(child)
                or hashlib.sha256(parent["objective"].encode()).hexdigest() != link["objective_sha256"]):
            return None
        cutoff = link["after_attempt"]
        if type(cutoff) != int or not 0 < cutoff <= len(parent["history"]):
            return None
        snapshots = {}
        saved = xfactor.attempt_checks(parent)
        ranking = xfactor.checked_progress(parent, saved, snapshots)
        best = ranking["best"]["attempt"] if ranking else None
        for number in chain((best,), (n for n in range(cutoff, 0, -1) if n != best)):
            if not number or number > cutoff or xfactor.user_context.affects(parent, number):
                continue
            check, owner = saved(number)
            if (owner is not parent or check.get("status") not in ("partial", "conditional", "verified")
                    or not isinstance(check.get("verified_claim"), str) or not check["verified_claim"].strip()
                    or not check.get("evidence_sha256")
                    or set(check["evidence_sha256"]) != set(parent["config"].get("evidence_files", []))
                    or parent["history"][number - 1]["response"].get("certificate") is None
                    or xfactor.current_evidence(check, parent, snapshots) is not check):
                continue
            evidence = {k: check[k] for k in ("status", "verified_claim", "assumptions", "verifier_scope")
                        if k in check}
            result = dict(original_objective=parent["objective"], attempt=number, historical_check=evidence,
                          request_id=parent["history"][number - 1]["response"]["request_id"])
            if len(xfactor.canonical_json(result)) <= 3500:
                return result
    except (OSError, TypeError, ValueError, KeyError):
        return None
    return None


def allocate(source, objective, *, config_path=None, rounds=None, additional=0):
    if not objective.strip() or (rounds is not None and rounds < 0) or additional < 0:
        raise ValueError("Supply a nonempty amended objective and nonnegative round allocations.")
    source = source.resolve(strict=True)
    config_name = str(config_path.resolve()) if config_path is not None else None
    key = hashlib.sha256(objective.encode("utf-8")).hexdigest()
    with xfactor.locked(source / ".command.lock"), xfactor.locked(source / ".lock"):
        parent = xfactor.restore_state(xfactor.read_record(source / "state.json"))
        xfactor.honour_cancellation(source, parent)
        if objective == parent["objective"]:
            raise ValueError("The amended objective is identical to the original. Resume the existing run.")
        child_id = hashlib.sha256((parent["id"] + ":" + key).encode()).hexdigest()
        child = source.parent / ("amendment-" + child_id[:32])
        receipt = parent.get("amendments", {}).get(key)
        request = {"config": config_name, "rounds": rounds, "additional_rounds": additional}
        if receipt and receipt["request"] != request:
            raise ValueError(
                f"This objective already has an authorized amendment at {child}. Resume that run."
            )
        if not receipt:
            successor, transferred = prepare(
                source, parent, child_id, objective, config_path, rounds, additional
            )
            receipt = {
                "run": str(child),
                "id": child_id,
                "transferred_rounds": transferred,
                "additional_rounds": additional,
                "request": request,
                "initial_sha256": hashlib.sha256(xfactor.canonical_json(successor).encode()).hexdigest(),
            }

        # Publish the child only after the parent's debit is durable. A retry of the
        # same operator request finishes an interrupted move without allocating again.
        child.mkdir(exist_ok=True, mode=0o700)
        if child.is_symlink() or not child.is_dir():
            raise ValueError("The amendment destination must be a local run directory.")
        sync_directory(child.parent)
        with xfactor.locked(child / ".command.lock"), xfactor.locked(child / ".lock"):
            saved = child / "state.json"
            staged = child / ".amendment-initial.json"
            committed = key in parent.get("amendments", {})
            if saved.exists():
                existing = xfactor.read_record(saved)
                if not committed or existing.get("id") != child_id or existing["objective"] != objective:
                    raise ValueError("The amendment destination already contains a different run.")
            else:
                if committed:
                    seed = xfactor.read_record(staged)
                    digest = hashlib.sha256(xfactor.canonical_json(seed).encode()).hexdigest()
                    if digest != receipt["initial_sha256"]:
                        raise ValueError("The staged amendment does not match its allocation.")
                else:
                    xfactor.save(staged, successor)
                    parent.setdefault("amendments", {})[key] = receipt
                    parent["steps"] -= receipt["transferred_rounds"]
                    complete = len(parent["history"])
                    if parent["pending"]:
                        parent["pending"]["remaining"] = parent["steps"] - complete
                    if parent["status"] == "active" and complete == parent["steps"]:
                        parent["status"] = "exhausted"
                    xfactor.save(source / "state.json", parent)
                os.replace(staged, saved)
            sync_directory(child)
    return {
        "run": str(child),
        "source": str(source),
        "source_status": parent["status"],
        "source_round_limit": parent["steps"],
        "transferred_rounds": receipt["transferred_rounds"],
        "additional_rounds": receipt["additional_rounds"],
        "resume_argv": [str(Path(xfactor.__file__).resolve().with_name("research")), "--resume", str(child)],
    }


def main(argv):
    parser = argparse.ArgumentParser(prog="research --amend", description=__doc__)
    parser.add_argument("source", type=xfactor.existing_run)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("objective", nargs="?")
    target.add_argument("--goal-file", type=Path, help="Exact revised UTF-8 objective")
    parser.add_argument("--config", type=Path, help="Trusted configuration for the new question")
    parser.add_argument(
        "--rounds", type=int, help="Rounds to transfer from the source (default: available rounds)"
    )
    parser.add_argument(
        "--additional-rounds", type=int, default=0, help="Explicitly authorize this many extra rounds"
    )
    args = parser.parse_args(argv)
    objective = args.goal_file.read_bytes().decode("utf-8") if args.goal_file else args.objective
    print(
        json.dumps(
            allocate(
                args.source,
                objective,
                config_path=args.config,
                rounds=args.rounds,
                additional=args.additional_rounds,
            ),
            indent=2,
        )
    )
