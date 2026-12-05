"""Build a private study sequence from current X Factor receipts."""

import hashlib
import json
import re
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

import xfactor
from integrations import learning, practice, study_tutor, user_context

DAY = 24 * 60 * 60

# These two totals come from the fabrication problem in exercise().
ROUTE_FOLLOWUPS = [
    {
        "when": "12",
        "observation": "12 is the time for cutting and finishing. A feasible plan supplies an upper bound. In the checked example, subtracting the start potential from the terminal potential gives the lower bound.",
        "certificate_pointer": "/labels/T",
        "question": "A loading dock can empty a truck in 18 minutes. Dividing the load takes 3 minutes, then the two crews finish in another 11 minutes. These are the only plans. What is the smallest time the dock can guarantee?",
        "worked_answer": "The split plan takes 3 + 11 = 14 minutes. Comparing it with 18 accounts for both plans.",
        "numeric": {"label": "Dock time in minutes", "answer": "14"},
    },
    {
        "when": "14",
        "observation": "14 is the time for direct finishing. The checked route provides an example of a complete plan with intermediate stops.",
        "certificate_pointer": "/route/1",
        "question": "A kiln has two programs. One runs for 11 minutes. The other preheats for 4 minutes and fires for 5 minutes. What is the shortest complete program?",
        "worked_answer": "The stages in the second program take 4 + 5 = 9 minutes, less than 11.",
        "numeric": {"label": "Kiln time in minutes", "answer": "9"},
    },
]


def digest(value):
    return hashlib.sha256(xfactor.canonical_json(value).encode("ascii")).hexdigest()


def catalog(run, watch=None):
    # Metadata is a refresh hint. Every lesson still comes from the ordinary evidence checks.
    def observe_inputs(owner, check):
        if watch is None or not isinstance(check.get("evidence_sha256"), dict):
            return
        root = xfactor.verification_root(owner).resolve()
        for name in check["evidence_sha256"]:
            relative = Path(name)
            if not relative.is_absolute():
                watch(root, relative)

    if watch is not None:
        watch(run, Path("state.json"))
        watch(run, Path("claim-checks"))
    with (run / "state.json").open() as source:
        state = xfactor.restore_state(json.load(source))
    cards, blocked = {}, []
    snapshots = {}
    saved = xfactor.attempt_checks(state)

    def add(key, label, attempt, record, check, response, scope, comparison=None):
        if user_context.affects(state, attempt):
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
        observe_inputs(state if "bound_verifier_sha256" in check else owner, check)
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
            if watch is not None:
                watch(run, path.relative_to(run))
            try:
                data, _ = xfactor.read_claim_receipt(run, claim_id)
                receipt = xfactor.decode_claim_receipt(state, claim_id, data)
                observe_inputs(receipt, receipt["check"])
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


def numeric_key(item):
    numeric = item.get("numeric")
    if (isinstance(numeric, dict) and isinstance(numeric.get("label"), str)
            and 0 < len(numeric["label"].strip()) <= 120 and decimal_text(numeric.get("answer"))):
        return numeric["label"], Decimal(str(numeric["answer"]))
    return None


def numeric_check(card, stage="transfer", item=None):
    if stage == "followup" and item:
        return numeric_key(item)
    if stage != "transfer":
        return None
    if item := authored(card, "transfer"):
        return numeric_key(item)
    if route_example(card):
        return "Time in whole minutes", Decimal(min(14, 5 + 7, 5 + 2 + 3))
    return None


def certificate_value(card, pointer):
    """Resolve a bounded JSON Pointer against this checked certificate only."""
    if pointer == "" and not isinstance(card["certificate"], (dict, list)):
        return card["certificate"]
    if not isinstance(pointer, str) or len(pointer) > 256 or not pointer.startswith("/"):
        raise ValueError("Choose a field in this certificate.")
    parts = pointer[1:].split("/")
    if len(parts) > 16 or re.search(r"~(?![01])", pointer):
        raise ValueError("Invalid certificate field.")
    value = card["certificate"]
    for raw in parts:
        key = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(value, dict) and key in value:
            value = value[key]
        elif isinstance(value, list) and re.fullmatch(r"0|[1-9][0-9]*", key) and int(key) < len(value):
            value = value[int(key)]
        else:
            raise ValueError("This field is absent from the checked certificate.")
    return value


def followup(card, event):
    """Offer one authored, evidence-linked exercise for an exact submitted value."""
    if not event or event["stage"] not in {"transfer", "followup"}:
        return None
    submitted = event.get("number", event.get("minutes"))
    value = decimal_text(event.get("trigger", submitted))
    primary = numeric_check(card)
    if value is None or not primary or Decimal(value) == primary[1]:
        return None
    transfer = authored(card, "transfer")
    rows = transfer.get("followups") if transfer else ROUTE_FOLLOWUPS
    if not isinstance(rows, list) or len(rows) > 12:
        return None
    matches = [row for row in rows if isinstance(row, dict) and decimal_text(row.get("when"))
               and Decimal(str(row["when"])) == Decimal(value)]
    if len(matches) != 1:
        return None
    item = matches[0]
    if not all(isinstance(item.get(k), str) and 0 < len(item[k].strip()) <= 4000
               for k in ("observation", "question", "worked_answer")):
        return None
    key = numeric_key(item)
    question, _ = exercise(card, "transfer")
    if not key or key[1] == primary[1] or item["question"].strip().casefold() == question.strip().casefold():
        return None
    try:
        certificate_value(card, item.get("certificate_pointer"))
    except ValueError:
        return None
    return item


def exercise(card, stage):
    if stage == "repeat":
        question, worked = exercise(card, "recall")
        return (
            question + " Then describe a different situation where you could use that reasoning. "
            "What condition would make the reasoning fail there?",
            worked + " Check that your example identifies the corresponding objects and that its "
            "failure condition removes an assumption the argument actually needs.",
        )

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


def tutor_rules(card, stage, item=None):
    if item is None:
        item = authored(card, stage)
    if item:
        rows = item.get("reasoning_prompts")
    elif stage in {"teachback", "repair", "recall"} and route_example(card):
        rows = study_tutor.ROUTE_PROMPTS
    else:
        return ()
    return study_tutor.rules(rows, lambda pointer: certificate_value(card, pointer))


def response_tutor_rules(card, event, item=None):
    if event.get("requested_tutor") is not True or event["version"] != card["version"]:
        return ()
    return tutor_rules(card, event["stage"], item)


def revision_prompt(card, last, focus):
    item = followup(card, last) if last["stage"] == "followup" else None
    rows = response_tutor_rules(card, last, item)
    prompts = {str(index): row for index, row in enumerate(rows)}
    if "tutor_revision" in last or focus not in prompts:
        raise ValueError("Choose a follow-up from the current response.")
    return prompts[focus]


def record_tutor_revision(card, events, last, form, now):
    focus = form.get("focus")
    prompt = revision_prompt(card, last, focus)
    response = form.get("answer", "").strip()
    if not response or len(response) > 4000:
        raise ValueError("Write a response of 1–4,000 characters.")
    events.append(dict(last, question=prompt["question"], answer=response,
                       answered_at=now, tutor_revision=int(focus)))


def status(card, events, now, plan=None):
    relevant = [e for e in events if e["lesson"] == card["key"] and e["version"] == card["version"]]
    if not relevant:
        return "teachback", None, None
    last = relevant[-1]
    if "reflection" not in last:
        return "compare", last, None
    if plan and (last["stage"] == "repeat" or last["stage"] == "transfer" and last["reflection"] == "ready"):
        return ("repeat_waiting" if now < plan["due"] else "repeat"), last, plan["due"]
    if last["stage"] == "repeat":
        return "complete", last, None
    if last["reflection"] == "retry_transfer":
        return "transfer", last, None
    if last["reflection"] == "followup":
        return ("followup" if followup(card, last) else "transfer"), last, None
    if last["stage"] == "followup":
        return ("followup" if last["reflection"] == "revisit" and followup(card, last) else "transfer"), last, None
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


def record_response(card, events, stage, form, now, last=None):
    response = form.get("answer", "").strip()
    if not response or len(response) > 4000:
        raise ValueError("Write a response of 1–4,000 characters.")
    item = followup(card, last) if stage == "followup" else None
    if stage == "followup" and not item:
        raise ValueError("Reopen the current transfer exercise.")
    q = item["question"] if item else exercise(card, stage)[0]
    event = {
        "lesson": card["key"],
        "version": card["version"],
        "source": card["record"],
        "stage": stage,
        "question": q,
        "answer": response,
        "answered_at": now,
    }
    if form.get("tutor") == "yes" and tutor_rules(card, stage, item):
        event["requested_tutor"] = True
    check = numeric_check(card, stage, item)
    if item:
        event["trigger"] = decimal_text(item["when"])
        event["certificate_pointer"] = item["certificate_pointer"]
    if check:
        value = decimal_text(form.get("number", ""))
        if value is None:
            raise ValueError("Enter a number in decimal notation, using up to 64 characters.")
        label, expected = check
        event.update(numeric_label=label, number=value, numeric_match=Decimal(value) == expected)
    events.append(event)
