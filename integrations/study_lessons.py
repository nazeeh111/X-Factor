"""Build a private study sequence from current X Factor receipts."""

import hashlib
import json
import re
from datetime import datetime, timezone
from decimal import Decimal

import xfactor
from integrations import learning, practice

DAY = 24 * 60 * 60


def digest(value):
    return hashlib.sha256(xfactor.canonical_json(value).encode("ascii")).hexdigest()


def catalog(run):
    with (run / "state.json").open() as source:
        state = xfactor.restore_state(json.load(source))
    cards, blocked = {}, []
    snapshots = {}
    saved = xfactor.attempt_checks(state)
    latest_note = max((item["after_attempt"] for item in state.get("user_context", [])), default=-1)

    def add(key, label, attempt, record, check, response, scope, comparison=None):
        if attempt <= latest_note:
            blocked.append(
                (
                    label,
                    "A researcher note arrived after this submission. Study resumes on a checked submission that incorporates the newer context.",
                )
            )
            return
        claim = check.get("verified_claim") or check["detail"]
        basis = digest(
            [
                state["id"],
                response.get("request_id"),
                state["objective"],
                scope,
                check,
                response.get("certificate"),
            ]
        )
        cards[key] = {
            "key": key,
            "label": label,
            "attempt": attempt,
            "record": record,
            "version": basis,
            "claim": claim,
            "finding": check,
            "certificate": response.get("certificate"),
            "objective": state["objective"],
            "scope": scope,
            "correction": comparison,
        }

    for number, entry in enumerate(state["history"], 1):
        response = entry["response"]
        if response.get("certificate") is None:
            continue
        label = f"Attempt {number}"
        check, owner = saved(number)
        current = xfactor.effective_attempt_check(state, number, check, owner, snapshots)
        if current.get("status") not in practice.CHECKED or current.get("needs_recheck"):
            blocked.append((label, current.get("detail", "Awaiting a current check.")))
            continue
        hashes = check.get("evidence_sha256", {})
        if not hashes or set(hashes) != set(owner["config"].get("evidence_files", [])):
            blocked.append(
                (label, "The verifier needs registered evidence files before this finding can be studied.")
            )
            continue
        scope = "Scoped claim" if check.get("verifier_scope") == "claim" else "Primary assessment"
        record = "state.json" + learning.assessment_anchor(state, number, check)
        add(
            str(number),
            label,
            number,
            record,
            check,
            response,
            scope,
            learning.correction(state, number, check),
        )

    directory = run / "claim-checks"
    if directory.is_dir() and not directory.is_symlink():
        for path in sorted(directory.glob("*.json")):
            claim_id = path.stem
            label = "Supplementary claim " + claim_id[:8]
            try:
                data, _ = xfactor.read_claim_receipt(run, claim_id)
                receipt = xfactor.decode_claim_receipt(state, claim_id, data)
                if not xfactor.claim_check_current(receipt, snapshots):
                    raise ValueError("The registered inputs changed. Recheck this claim.")
            except ValueError as exc:
                blocked.append((label, str(exc)))
                continue
            add(
                claim_id,
                label,
                receipt["attempt"],
                str(path.relative_to(run)),
                receipt["check"],
                receipt["response"],
                "Supplementary claim",
            )
    return state["objective"], cards, blocked


def route_example(card):
    cert = card["certificate"]
    if not isinstance(cert, dict) or not {"route", "cost", "labels"} <= cert.keys():
        return False
    return card["claim"] == f"The minimum total route cost from S to T is {cert['cost']}."


def decimal_text(value):
    if type(value) not in {int, str}:
        return None
    value = str(value).strip()
    if len(value) <= 64 and re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)", value):
        return value
    return None


def authored(card, stage):
    material = card["finding"].get("study_exercise")
    if not isinstance(material, dict):
        return None
    item = material.get({"repair": "prerequisite", "transfer": "transfer"}.get(stage))
    if not isinstance(item, dict):
        return None
    if not all(
        isinstance(item.get(k), str) and 0 < len(item[k].strip()) <= 4000
        for k in ("question", "worked_answer")
    ):
        return None
    return item


def numeric_check(card):
    if item := authored(card, "transfer"):
        numeric = item.get("numeric")
        if (
            isinstance(numeric, dict)
            and isinstance(numeric.get("label"), str)
            and 0 < len(numeric["label"].strip()) <= 120
            and decimal_text(numeric.get("answer"))
        ):
            return numeric["label"], Decimal(str(numeric["answer"]))
        return None
    if route_example(card):
        return "Time in whole minutes", Decimal(min(14, 5 + 7, 5 + 2 + 3))
    return None


def exercise(card, stage):
    """Return the prompt and comparison separately. Only send comparisons after a response."""
    finding = card["finding"]
    evidence = f"{card['claim']} {finding['detail']}" if card["claim"] != finding["detail"] else card["claim"]
    if item := authored(card, stage):
        return item["question"], item["worked_answer"]
    if stage == "transfer":
        if route_example(card):
            return (
                (
                    "A fabrication shop can finish a part directly in 14 minutes. Cutting it first takes 5 minutes. "
                    "After cutting, finishing takes 7 minutes, or a 2-minute press leaves 3 minutes of finishing. "
                    "These are all the options. What is the least time the shop needs? Explain your reasoning."
                ),
                (
                    "Compare the complete production plans. Direct finishing takes 14 minutes, cut and finish "
                    "takes 12, and cut, press and finish takes 10. All the allowed plans have been accounted for."
                ),
            )
        if finding["status"] == "conditional":
            return (
                (
                    "A calibration guarantee covers sensors at 10–20 °C. Sensor A ran at 15 °C and sensor B "
                    "at 24 °C. What can you tell the engineer about the two readings?"
                ),
                (
                    "The calibration guarantee applies to A. B lies outside the tested temperature range. "
                    "Its reading could still be accurate, but needs a separate basis."
                ),
            )
        if finding["status"] == "partial":
            return (
                (
                    "A lab measured the sugar in the first two of three jars: 2 g and 5 g. The jars have "
                    "no other labels. What can the lab publish about their combined sugar content?"
                ),
                (
                    "The first two jars contain 7 g together. The three jars contain at least 7 g. "
                    "An exact total requires measuring the third jar."
                ),
            )
        return (
            (
                "A technician finds a wiring arrangement that lights all three lamps on a test board. "
                "A colleague says the board has exactly one working arrangement. How would you respond?"
            ),
            (
                "The observed arrangement establishes that at least one works. Establishing uniqueness "
                "also requires ruling out every distinct alternative or proving that none can work."
            ),
        )
    if stage == "recall":
        return (
            "From memory, state the finding, reconstruct one step that supports it, and name its scope.",
            evidence,
        )
    if stage == "repair":
        return (
            "Focus on one piece of evidence. What did the checker actually look at, and what did it establish?",
            evidence,
        )
    if card["correction"]:
        _, question, worked = learning.correction_exercise(card["correction"])
        return question, worked
    _, question, _, worked = learning.exercise(
        card["objective"], finding, {"certificate": card["certificate"]}
    )
    return question, worked


def status(card, events, now):
    relevant = [e for e in events if e["lesson"] == card["key"] and e["version"] == card["version"]]
    if not relevant:
        return "teachback", None, None
    last = relevant[-1]
    if "reflection" not in last:
        return "compare", last, None
    if last["reflection"] == "revisit":
        return ("repair" if last["stage"] in {"repair", "teachback"} else last["stage"]), last, None
    if last["stage"] in {"teachback", "repair"}:
        due = last["reviewed_at"] + DAY
        return ("waiting" if now < due else "recall"), last, due
    if last["stage"] == "recall":
        return "transfer", last, None
    return "complete", last, None


def when(timestamp):
    return datetime.fromtimestamp(timestamp, timezone.utc).strftime("%d %b %Y, %H:%M UTC")


def record_response(card, events, stage, form, now):
    response = form.get("answer", "").strip()
    if not response or len(response) > 4000:
        raise ValueError("Write a response of 1–4,000 characters.")
    q, _ = exercise(card, stage)
    event = {
        "lesson": card["key"],
        "version": card["version"],
        "source": card["record"],
        "stage": stage,
        "question": q,
        "answer": response,
        "answered_at": now,
    }
    if stage == "transfer" and (check := numeric_check(card)):
        value = decimal_text(form.get("number", ""))
        if value is None:
            raise ValueError("Enter a number in decimal notation, using up to 64 characters.")
        label, expected = check
        event.update(numeric_label=label, number=value, numeric_match=Decimal(value) == expected)
    events.append(event)
