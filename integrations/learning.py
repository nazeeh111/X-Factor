"""Render evidence-linked lessons from a committed investigation snapshot."""

import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from integrations.three_cubes import target

MODES = ("off", "throughout", "end", "both")
NOTE_FIELDS = ("intuition", "self_explanation", "next_test", "answer")
REQUEST = {
    "field": "learning_note",
    "instructions": (
        "After preparing the research response, you may include a separate learning_note object "
        "with short text fields intuition, self_explanation, next_test, and optional answer. "
        "Explain one task-specific concept and pose one question inviting the learner to explain "
        "the reasoning before reading its answer. Suggest one concrete test. Phrase the answer "
        "in terms of what the proposed evidence could establish and where its scope ends. "
        "The checker has not run yet, so make no claims about its ruling. "
        "Omitting this object does not change the research submission."
    ),
}


def mode(state):
    return state.get("learning", "off")


def during(state):
    return mode(state) in {"throughout", "both"}


def at_end(state):
    return mode(state) in {"end", "both"}


def note(raw):
    if not isinstance(raw, dict):
        return {}
    return {key: value.strip()[:700] for key in NOTE_FIELDS
            if isinstance(value := raw.get(key), str) and value.strip()}


def excerpt(value, limit=900):
    return "".join(character if character.isprintable() else " "
                   for character in str(value))[:limit]


def correction(state, attempt, check):
    # xfactor imports this module to render scheduled lessons.
    from xfactor import changed_check_fields, check_timeline

    if not attempt or not check or check.get("needs_recheck"):
        return None
    timeline = check_timeline(state, attempt)
    if len(timeline) < 2 or timeline[-1][1] is not check:
        return None

    after, _ = timeline[-1]
    for before, earlier in reversed(timeline[:-1]):
        fields = changed_check_fields(earlier, check)
        if not fields:
            continue
        if earlier["status"] == check["status"] == "unresolved":
            return None
        old = earlier.get("evidence_sha256", {})
        new = check.get("evidence_sha256", {})

        def record(locator, finding):
            preview = {key: excerpt(finding[key], 500)
                       for key in ("status", "detail", "verified_claim", "verifier_scope") if key in finding}
            if "assumptions" in fields and "assumptions" in finding:
                premises = json.dumps(finding["assumptions"], ensure_ascii=False, sort_keys=True)
                preview["assumptions"] = excerpt(premises, 500) + ("…" if len(premises) > 500 else "")
            return {"locator": locator, "finding": preview}

        changed_inputs = sum(old.get(name) != new.get(name) for name in old.keys() | new.keys())
        return {"before": record(before, earlier), "after": record(after, check),
                "changed_fields": fields, "changed_inputs": changed_inputs}
    return None


def correction_exercise(comparison):
    before, after = (comparison[side]["finding"] for side in ("before", "after"))
    if comparison["changed_fields"] == ["evidence_sha256"]:
        title = "How the assessment was revalidated"
        question = "What did the checker need to establish again after the registered inputs changed?"
    else:
        title = "Why the assessment changed"
        question = "What conclusion does the newer check support, and what would need more evidence?"

    def summary(finding):
        scope = " (claim scope)" if finding.get("verifier_scope") == "claim" else ""
        statement = f" {finding['verified_claim']}" if finding.get("verified_claim") else ""
        return f"{finding['status']}{scope}. {finding['detail']}{statement}"

    answer = f"Earlier assessment — {summary(before)} Latest recheck — {summary(after)}"
    if "assumptions" in comparison["changed_fields"]:
        premises = (f"Earlier premises — {before.get('assumptions', 'unspecified')}. "
                    f"Current premises — {after.get('assumptions', 'unspecified')}.")
        if set(comparison["changed_fields"]) <= {"assumptions", "evidence_sha256"}:
            answer = f"{premises} Current assessment — {summary(after)}"
        else:
            answer += " " + premises
    count = comparison["changed_inputs"]
    if count:
        answer += f" {count} registered input{'s' if count != 1 else ''} changed between the records."
    if after["status"] == "unresolved":
        answer += " Applying the earlier conclusion to the current inputs needs a supporting check."
    elif after["status"] in {"partial", "conditional"} or after.get("verifier_scope") == "claim":
        answer += " Use the latest check's stated scope when drawing a conclusion about the objective."
    return title, question, answer


def state_anchor(locator):
    if "recheck" in locator:
        return f"#/rechecks/{locator['recheck'] - 1}"
    return f"#/history/{locator['attempt'] - 1}"


def assessment_anchor(state, number, check):
    if not number:
        return ""
    from xfactor import check_timeline, recorded_check

    saved = recorded_check(state) if check and check.get("needs_recheck") else check
    for locator, finding in reversed(check_timeline(state, number)):
        if finding is saved:
            return state_anchor(locator)
    # A changed configuration can leave this submitted attempt awaiting a recheck.
    return state_anchor({"attempt": number})


def links(state, response):
    seen = set()
    supplied = state["config"].get("sources")
    sources = supplied if isinstance(supplied, list) else []
    for source in sources + response.get("sources", []):
        url = source.get("url") if isinstance(source, dict) else source
        if not isinstance(url, str) or url in seen or not re.fullmatch(r'https?://[^\s<>()\x00-\x1f\x7f]+', url):
            continue
        try:
            if not urlsplit(url).hostname:
                continue
        except ValueError:
            continue
        seen.add(url)
        yield f"<{url}>"


def worked_example(check, certificate):
    text = check.get("worked_example")
    if (check["status"] in {"verified", "partial", "conditional"} and certificate is not None
            and isinstance(text, str) and text.strip()):
        text = text.strip()
        return excerpt(text, 900) + ("…" if len(text) > 900 else "")
    return ""


def witness_exercise(objective, check, certificate):
    if check["status"] not in {"verified", "partial", "conditional"}:
        return None
    if worked := worked_example(check, certificate):
        return (
            "Follow one calculation or inference from the submitted certificate to the recorded conclusion.",
            "Which intermediate step can you reproduce, and how does it support the checker's statement?",
            "Choose one input or assumption to change. Predict which step you would have to check again.",
            worked,
        )
    if isinstance(certificate, dict) and certificate:
        field, value = next(iter(certificate.items()))
        location = f"the `{excerpt(field, 100)}` field"
    elif isinstance(certificate, list) and certificate:
        location, value = "the first certificate entry", certificate[0]
    elif type(certificate) is int:
        location, value = "the submitted integer certificate", certificate
    else:
        return None

    n = target(objective) if isinstance(certificate, list) else None
    if (n is not None and len(certificate) == 3 and all(type(x) is int for x in certificate)
            and check.get("verified_claim") == f"There exist three integers whose cubes sum to {n}."
            and sum(x**3 for x in certificate) == n):
        first, _, _ = certificate
        difference = 3 * first**2 + 3 * first + 1
        return (
            "For an existence statement, one triple suffices. The integer cubes can cancel even when the entries are large.",
            f"If you replace the first entry {first} with {first + 1} and keep the other two fixed, how does the sum change? Which equality must still hold?",
            f"Predict the change by expanding `({first} + 1)^3 - ({first})^3`, then compare the new sum with {n}.",
            f"Only the first cube changes. The difference is `3a² + 3a + 1` at `a = {first}`, "
            f"which is {difference}. The new sum is {n + difference}, so this changed triple does not certify the target {n}.",
        )
    shown = excerpt(json.dumps(value, ensure_ascii=False), 140)
    mutation = f"replace {location} {shown} with {value + 1}" if type(value) is int else f"change {location}, currently {shown}"
    return (
        "The certificate gives the checker concrete inputs. The checked statement sets the scope of the conclusion.",
        f"If you {mutation} and leave the rest fixed, which part of the check, if any, would this affect?",
        "Trace where the checker reads that input. Test your prediction on a separate candidate.",
        f"The submitted certificate contained {location} = {shown}. The checker reported: {excerpt(check['detail'], 400)} "
        "The altered certificate would need its own assessment.",
    )


def exercise(objective, check, response):
    witness = witness_exercise(objective, check, response.get("certificate"))
    if witness:
        return witness
    status = check.get("status")
    claim = excerpt(check.get("verified_claim") or response.get("claim", "the stated objective"), 350)
    if status == "verified":
        return (
            "The certificate and checker connect a concrete piece of evidence to a claim. Its wording sets the scope of the conclusion.",
            f"Explain how the certificate supports the claim about {claim!r}. Which assumption would you need to check first?",
            "Recompute one relation from the certificate or trace one implication against the original objective.",
            "Compare the recomputed relation or implication with the exact checker statement. Its conclusion is limited to that statement and its assumptions.",
        )
    if status in {"partial", "conditional"}:
        return (
            "A result can constrain the objective while leaving a case, an assumption, or an implication open.",
            f"Given the recorded assessment about {claim!r}, name one case or inference needed to settle the whole objective.",
            "Choose one uncovered case or hypothesis and design a check whose result would distinguish the narrower claim from the full objective.",
            "State the scope recorded by the checker, then identify a specific untested case or unverified hypothesis connecting that scope to the full objective.",
        )
    if "observation" in check:
        return (
            "A tool observation can guide a conjecture. A separate certificate is needed to establish what the observation suggests.",
            "Which part of the observation could become a checkable claim, and what evidence would the checker need?",
            "Formulate a claim with a stated scope and recompute a decisive example independently.",
            "Codify the observation as a candidate and identify the exact scope the proposed certificate could support.",
        )
    return (
        "A research attempt exposes assumptions and testable consequences even when it yields no checked result.",
        "What is one finding that would distinguish this candidate from a plausible alternative?",
        "Choose the smallest example or implication that would separate the two possibilities.",
        "State both predictions for the same test. A decisive observation needs to agree with one prediction and conflict with the other.",
    )


def recap_history(state, history, state_uri):
    from integrations import user_context

    from xfactor import attempt_receipt, changed_check_fields

    # The opening assessment already covers the latest submission and its rechecks.
    corrections = {}
    for position, record in enumerate(state.get("rechecks", [])):
        attempt = record["attempt"]
        if attempt == len(state["history"]):
            continue
        original = history[attempt - 1]["check"]
        checked = record["check"]
        if (attempt in corrections or changed_check_fields(original, checked)
                or (not checked.get("verified_claim") and original["detail"] != checked["detail"])):
            corrections[attempt] = position

    lines = ["", "**Investigation so far**", ""]
    indices = range(len(history))
    if len(history) > 8:
        # Keep both ends, the most recent scientific outcomes, changes of approach and correction.
        newest = {}
        for i, item in enumerate(history):
            newest[item["check"]["status"]] = i
            pathway = item.get("research", {}).get("pathway", {})
            if pathway.get("mode"):
                newest[pathway["mode"]] = i
        selected = {0, len(history) - 1, *newest.values()}
        if corrections:
            selected.add(max(corrections, key=corrections.get) - 1)
        indices = sorted(selected)
        lines.append(f"Showing {len(indices)} turning points from {len(history)} attempts. "
                     "The complete history is available in the research notebook.")

    snapshots = {}
    for position in indices:
        attempt = position + 1
        entry = history[position]
        link = f"[Attempt {attempt}]({state_uri}#/history/{position})"
        if user_context.affects(state, attempt):
            lines.append(f"- {link} · Historical assessment. {user_context.PENDING_REVIEW}")
            continue
        if attempt in corrections:
            record = f"[Independent recheck]({state_uri}#/rechecks/{corrections[attempt]})"
            if entry["response"].get("certificate") is None:
                lines.append(f"- {link} · {record}. This submission has no saved certificate.")
                continue
            receipt = attempt_receipt(state, attempt, snapshots)
            checked = receipt["effective_check"]
            scope = " (scoped claim)" if checked.get("verifier_scope") == "claim" else ""
            label = f"{record} · {checked['status']}{scope}"
        else:
            checked = entry["check"]
            label = f"recorded {checked['status']}"
        statement = excerpt(checked.get("verified_claim") or checked["detail"], 350)
        lines.append(f"- {link} {label} — {statement}")
    return lines


def lesson(root, state, latest, *, kind, attempt=None, answers=False, stop=None, replay=False):
    from integrations import user_context

    replay = replay or answers
    history = state["history"]
    if attempt is not None and (kind != "milestone" or not 1 <= attempt <= len(history)):
        raise ValueError("--attempt requires a committed milestone attempt number")
    number = len(history) if attempt is None else attempt
    historical = number < len(history)
    entry = history[number - 1] if number else {}
    response = entry.get("response", {})
    check = (entry["check"] if historical else latest) or {
        "status": "unresolved", "detail": "No attempt has been committed yet."
    }
    comparison = None if historical else correction(state, number, check)

    title = "Learning milestone" if kind == "milestone" else "Learning recap"
    if kind == "milestone" and number:
        title += f" · attempt {number}"
    state_uri = (Path(root).resolve() / "state.json").as_uri()
    if user_context.affects(state, number):
        lines = [f"## {title}", "", user_context.PENDING_REVIEW, "",
                 f"[Historical assessment]({state_uri}{assessment_anchor(state, number, check)})"]
        if kind == "recap" and number > 1:
            lines.extend(recap_history(state, history[:-1], state_uri))
        return "\n".join(lines) + "\n"
    evidence = state_uri + (f"#/history/{number - 1}" if number else "")
    assessment_record = state_uri + assessment_anchor(state, number, check)
    run_status = "needs_recheck" if state["status"] == "verified" and check.get("needs_recheck") else state["status"]
    label = "Historical assessment" if historical else "Current assessment"
    statement = check.get("verified_claim") or check["detail"]
    scope = " (scoped claim)" if check.get("verifier_scope") == "claim" else ""
    lines = [f"## {title}", "", f"**{label}** — {check['status']}{scope}. {excerpt(statement)}"]
    if statement != check["detail"]:
        lines.append(excerpt(check["detail"]))
    if scope and check["status"] == "verified":
        lines.append("The broader objective still needs its own check.")
    records = f"[Checkpoint record]({assessment_record})"
    if "observation" in check and not replay:
        records += f" · [Open the tool observation]({assessment_record}/check/observation)"
    lines.append(records)
    if replay or kind == "recap":
        limit = 900 if replay else 200
        objective = excerpt(state["objective"], limit).strip()
        if len(state["objective"]) > limit:
            objective += "…"
        lines.extend(["", f"[Objective]({state_uri}#/objective) — {objective}"])
    lines.extend(["", f"**Checkpoint** — {number} committed attempt{'s' if number != 1 else ''}. "
                  + ("Historical snapshot." if historical else f"Run state: {run_status}.")])
    if stop:
        lines.extend(["", f"**Stop condition** — {stop}"])
    elif kind == "recap" and run_status == "active":
        lines.extend(["", "**Progress recap** — Investigation still open."])

    timeline = history[:-1] if kind == "recap" and not replay and entry.get("check") is check else history
    if kind == "recap" and timeline:
        lines.extend(recap_history(state, timeline, state_uri))

    if replay:
        if check.get("evidence_sha256"):
            from xfactor import verification_root

            for name, digest in check["evidence_sha256"].items():
                source = (verification_root(state) / name).absolute().as_uri() if not historical else evidence
                lines.extend(["", f"[{excerpt(name, 300)}]({source}) · SHA-256 `{digest}`"])
        if response.get("claim") and "verified_claim" not in check and entry.get("origin") != "invalid model output":
            lines.extend(["", f"**Candidate claim (unchecked)** — {excerpt(response['claim'])}"])
        if response.get("certificate") is not None:
            certificate = excerpt(json.dumps(response["certificate"], ensure_ascii=False), 500)
            lines.extend(["", f"**Submitted certificate excerpt** — {certificate}"])
        if "observation" in check:
            observation = excerpt(json.dumps(check["observation"], ensure_ascii=False), 500)
            lines.extend(["", f"**Recorded tool observation** — {observation}"])
        sources = list(links(state, response))
        if sources:
            lines.extend(["", "**Source links (recorded context)** — " + ", ".join(sources)])

    recap_only = kind == "recap" and not replay
    if comparison:
        title, question, answer = correction_exercise(comparison)
        before, after = (state_uri + state_anchor(comparison[side]["locator"]) for side in ("before", "after"))
        lines.extend(["", f"**{title}**", "These records assessed the same saved candidate.",
                      f"[Earlier assessment]({before}) · [Latest recheck]({after})"])
        if not recap_only:
            lines.extend(["", f"**Explain it yourself** — {question}"])
        if answers:
            lines.extend(["", f"**Worked guidance** — {answer}"])
        elif not recap_only:
            lines.extend(["", "Replay with `--answers` to see worked guidance."])
        return "\n".join(lines) + "\n"

    if recap_only:
        return "\n".join(lines) + "\n"

    intuition, question, next_test, answer = exercise(state["objective"], check, response)
    lines.extend(["", f"**Intuition** — {intuition}"])
    teaching = (entry.get("teaching") or {}) if check is entry.get("check") else {}
    if teaching.get("intuition"):
        lines.append(f"Teaching suggestion (unchecked) — {excerpt(teaching['intuition'])}")
    lines.extend(["", f"**Explain it yourself** — {question}"])
    if replay and teaching.get("self_explanation"):
        lines.append(f"Optional model-generated exercise — {excerpt(teaching['self_explanation'])}")
    if replay:
        lines.extend(["", f"**Next test** — {next_test}"])
        if teaching.get("next_test"):
            lines.append(f"Model-generated test idea (unchecked) — {excerpt(teaching['next_test'])}")
        elif response.get("next_action"):
            lines.append(f"Recorded research suggestion (unchecked) — {excerpt(response['next_action'])}")
    if answers:
        lines.extend(["", f"**Worked guidance** — {answer}"])
        if worked_example(check, response.get("certificate")):
            lines.append(f"[Checker’s worked example]({assessment_record}/check/worked_example)")
        if teaching.get("answer"):
            lines.append(f"Model-generated answer (unchecked) — {excerpt(teaching['answer'])}")
    else:
        lines.extend(["", "Replay with `--answers` to see worked guidance."])
    return "\n".join(lines) + "\n"
