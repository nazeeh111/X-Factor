"""Dependency checks for the existing attempt ledger. Reading a trace never runs a command."""
import hashlib
import json
from pathlib import Path

from integrations import attribution, observations, user_context


def validate_groups(config):
    groups = config.get("evidence_groups")
    if "evidence_groups" not in config:
        return
    # The trusted common manifest (including verifier code and controls) is never narrowed.
    if (not config.get("verifier") or not isinstance(config.get("evidence_files"), list)
            or not config["evidence_files"] or not isinstance(groups, dict)
            or not groups or any(not key.strip() or not isinstance(files, list) or not files
                or any(not isinstance(name, str) or not name or Path(name).is_absolute() or ".." in Path(name).parts
                       for name in files) for key, files in groups.items())):
        raise ValueError("evidence_groups needs common evidence_files and named lists of local verifier inputs")


def all_files(config):
    common = config.get("evidence_files", [])
    if not config.get("evidence_groups"):
        return common
    return list(dict.fromkeys(common + [name for group in config["evidence_groups"].values() for name in group]))


def files(config, response):
    common = config.get("evidence_files", [])
    groups = config.get("evidence_groups")
    if not groups:
        return common
    cert = response.get("certificate")
    group = cert.get("evidence_group") if isinstance(cert, dict) else None
    if not isinstance(group, str) or group not in groups:
        raise ValueError("The certificate must select a registered evidence_group.")
    # Calibration is part of the verdict. A control can use a different group.
    return all_files(config) if config.get("verifier_controls") else list(dict.fromkeys(common + groups[group]))


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def claim_digest(response, check):
    """A stable link from a dependent verdict to a version of a supporting attempt."""
    import xfactor
    return digest([response["request_id"], response["certificate"], xfactor.scientific_fields(check)])


def dependencies(state, response, *, before=None, snapshots=None):
    """Bind earlier checked statements, conditions, certificates and all upstream evidence."""
    import xfactor
    if "depends_on" not in response:
        return {}
    refs = response["depends_on"]
    history = state["history"]
    if before is None:
        before = next((i for i, entry in enumerate(history, 1)
                       if entry["response"]["request_id"] == response["request_id"]), len(history) + 1)
    if (not isinstance(refs, list) or not refs or len(refs) > 64
            or any(type(i) is not int or not 1 <= i < before for i in refs) or len(set(refs)) != len(refs)
            or response.get("certificate") is None or "tool_call" in response or not state["config"].get("evidence_files")):
        raise ValueError("depends_on requires distinct earlier checked attempt numbers and a registered certificate")
    if snapshots is None:
        snapshots = {}
    lookup = xfactor.attempt_checks(state)
    result = {}
    for i in sorted(refs):
        entry = history[i - 1]["response"]
        check, owner = lookup(i)
        key = ("claim", id(state), i)
        if key not in snapshots:
            if (owner is not state or user_context.affects(state, i) or entry.get("certificate") is None
                    or check.get("status") not in ("verified", "partial", "conditional")
                    or not isinstance(check.get("verified_claim"), str) or not check["verified_claim"].strip()
                    or (check["status"] == "conditional" and not observations.usable_premises(check.get("assumptions")))
                    or not check.get("evidence_sha256")
                    or set(files(state["config"], entry)) != check["evidence_sha256"].keys()):
                raise ValueError(f"depends_on attempt {i} needs a current checked claim")
            # An older claim can only cite smaller attempt numbers, even in a restored ledger.
            if dependencies(state, entry, before=i, snapshots=snapshots) != check.get("dependency_sha256", {}):
                raise ValueError(f"depends_on attempt {i} has changed premises")
            if xfactor.current_inputs(check, state, snapshots) is not check:
                raise ValueError(f"depends_on attempt {i} has stale evidence")
            snapshots[key] = claim_digest(entry, check)
        result[str(i)] = snapshots[key]
    return result


def dependency_error(state, check, snapshots, response=None):
    pins = check.get("dependency_sha256")
    if response is not None:
        refs = response.get("depends_on", [])
        if (not isinstance(refs, list) or any(type(n) is not int for n in refs)
                or not isinstance(pins or {}, dict) or len(refs) != len(pins or {})
                or {str(n) for n in refs} != set(pins or {})):
            return "The declared supporting attempts do not match the saved evidence."
    if pins is None:
        return None
    if not isinstance(pins, dict) or not pins or not state.get("history"):
        return "The supporting attempts are unavailable."
    try:
        refs = [int(n) for n in pins]
        latest = (dependencies(state, response, snapshots=snapshots) if response is not None else
                  dependencies(state, {"depends_on": refs, "certificate": True},
                               before=len(state["history"]) + 1, snapshots=snapshots))
        if latest != pins:
            return "A supporting claim or its evidence changed."
    except (ValueError, TypeError, KeyError, RecursionError) as error:
        return str(error)
    return None


def ancestors(state, response):
    """Return a topologically ordered closure of the earlier submissions."""
    pending = list(response.get("depends_on", []))
    found = set()
    while pending:
        number = pending.pop()
        if number not in found:
            if type(number) is not int or not 1 <= number <= len(state["history"]):
                raise ValueError("Invalid supporting attempt number")
            found.add(number)
            pending.extend(state["history"][number - 1]["response"].get("depends_on", []))
    return sorted(found)


def rows(state, *, project=True):
    import xfactor
    lookup = xfactor.attempt_checks(state)
    snapshots = {}
    for number, entry in enumerate(state["history"], 1):
        reply = entry["response"]
        if ("tool_call" in reply or entry["check"].get("research_checkpoint")
                or reply.get("certificate") is None):
            continue
        check, owner = lookup(number)
        parents = reply.get("depends_on", [])
        error = dependency_error(state, check, snapshots, reply)
        diagnostic = None
        if user_context.affects(state, number):
            status = "disputed"
        elif owner is not state or not check.get("evidence_sha256"):
            status = "unregistered"
        elif error:
            status = "blocked"
        elif set(files(state["config"], reply)) != check["evidence_sha256"].keys():
            status = "stale"
            error = "The registered evidence manifest changed."
        elif (current := xfactor.current_inputs(check, state, snapshots)) is not check:
            status = "stale"
            diagnostic = current
            error = current["detail"]
        elif check["status"] == "unresolved":
            status = "unresolved"
        else:
            status = "current"
        if not project:
            yield dict(attempt=number, state=status, depends_on=parents)
            continue
        row = dict(attempt=number, request_id=reply.get("request_id"), state=status, depends_on=parents,
                   status=check["status"],
                   statement=check.get("verified_claim"), assumptions=check.get("assumptions", []),
                   sources=reply.get("sources", []), evidence_sha256=check.get("evidence_sha256", {}),
                   certificate_sha256=digest(reply["certificate"]))
        if "request_id" in reply and check.get("verified_claim"):
            row["claim_sha256"] = claim_digest(reply, check)
        if "verifier_scope" in check:
            row["verifier_scope"] = check["verifier_scope"]
        if metric := xfactor.checked_metric(check):
            row["progress_metric"] = metric
        if "dependency_sha256" in check:
            row["dependency_sha256"] = check["dependency_sha256"]
        if error:
            row["reason"] = error
        if diagnostic and "changed_inputs" in diagnostic:
            row["changed_inputs"] = diagnostic["changed_inputs"]
            row["changed_input_count"] = diagnostic["changed_input_count"]
        if status == "current":
            assessment = attribution.for_finding(state, check, number)
            if assessment:
                row["prior_work"] = assessment
        yield row


def trace(state, rechecked=(), *, root=None):
    result = dict(objective=state["objective"], remaining=state["steps"] - len(state["history"]),
                  rechecked=list(rechecked), findings=list(rows(state)))
    assessments = [dict(assessment, attempt=i)
                   for i, entry in enumerate(state["history"], 1)
                   if (assessment := entry.get("research", {}).get("assessment")) and assessment.get("sources")]
    if assessments:
        result["source_assessments"] = assessments
    if state["config"].get("sources"):
        result["objective_sources"] = state["config"]["sources"]
    if root is not None and state["config"].get("verifier"):
        # No environment, adapter credentials or untrusted command text in the instructions.
        result["retest_argv"] = [str(Path(__file__).resolve().parents[1]/"research"), "--retest", str(root), "--all"]
    return result


def retest(root, state, *, fresh):
    """Recompute in submission order. Commit each finished check before spending more."""
    import xfactor
    if xfactor.has_checkpoint(root, state):
        raise ValueError("Finish the saved response before retesting.")
    if not state["config"].get("verifier"):
        raise ValueError("Retesting requires the original trusted verifier.")
    checked = []
    for row in rows(state, project=False):
        number = row["attempt"]
        if row["state"] == "disputed":
            continue
        if row["state"] == "unregistered":
            # No drift detection is possible here. Only explicitly re-run the
            # same checker. A replaced authority or interrupted premise needs review.
            saved, owner = xfactor.attempt_checks(state)(number)
            if (not fresh or owner is not state or saved.get("needs_recheck")
                    or all_files(state["config"])):
                continue
        if row["state"] not in {"stale", "blocked"} and not fresh and not row["depends_on"]:
            continue
        candidate = state["history"][number - 1]["response"]
        if row["depends_on"]:
            # Re-read after each parent recheck. A rejected premise blocks its descendants.
            try:
                current = dependencies(state, candidate, before=number)
            except ValueError:
                continue
            saved = xfactor.attempt_checks(state)(number)[0]
            if (not fresh and row["state"] != "stale" and current == saved.get("dependency_sha256")
                    and xfactor.current_inputs(saved, state) is saved):
                continue
        if xfactor.honour_cancellation(root, state):
            break
        xfactor.recheck_attempt(root, state, number, candidate)
        checked.append(number)
    return trace(state, checked, root=root)


def require_conditions(check, inputs):
    """A conclusion using a conditional premise must explicitly carry its conditions."""
    if check["status"] == "unresolved":
        return check
    conditions = [p["assumptions"] for p in inputs.values() if p["status"] == "conditional"]
    if not conditions:
        return check

    def parts(value):
        return {digest(item) for item in (value if isinstance(value, list) else [value])}

    if (check["status"] == "conditional" and observations.usable_premises(check.get("assumptions"))
            and all(parts(condition) <= parts(check["assumptions"]) for condition in conditions)):
        return check
    return dict(status="unresolved", detail="The checker omitted conditions of a supporting claim. "
                "Carry the assumptions in a conditional verdict or establish the claim independently.")


def premises(state, dependencies):
    """Give the trusted checker the exact statements it may use, never the proposer's prose."""
    import xfactor
    lookup = xfactor.attempt_checks(state)
    fields = ("status", "verified_claim", "assumptions", "verifier_scope")
    return {key: {f: check[f] for f in fields if f in check}
            for key in dependencies for check, _ in [lookup(int(key))]}
