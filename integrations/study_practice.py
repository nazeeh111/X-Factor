"""Versioned repeat plans and optimistic concurrency for private study drafts."""

import secrets

DAY = 86400
INTERVALS = (3, 7, 14)
QUESTION_STAGES = {"teachback", "repair", "recall", "transfer", "followup", "repeat"}


def token():
    return secrets.token_urlsafe(16)


def current_plan(card, plans):
    plan = plans.get(card["key"])
    return plan if plan and plan["version"] == card["version"] else None


def update_plan(path, form, card, plans, stage, now):
    key = card["key"]
    previous = plans.get(key)
    if form.get("plan", "") != (previous or {}).get("id", ""):
        raise ValueError("This practice plan changed in another tab. Reopen it to make changes.")
    if path == "cancel":
        if not previous:
            raise ValueError("This finding has no repeat practice schedule.")
        plans.pop(key)
        return
    interval = form.get("days")
    if interval not in {str(i) for i in INTERVALS}:
        raise ValueError("Choose a supported interval for repeat practice.")
    if stage not in {"complete", "repeat_waiting", "repeat"}:
        raise ValueError("Finish your current comparison before scheduling another practice date.")
    plans[key] = {"version": card["version"], "id": token(),
                  "days": int(interval), "due": now + int(interval) * DAY}


def advance(plan, now):
    plan.update(due=now + plan["days"] * DAY, id=token())


def scope(card, stage, turn, plan):
    return {"version": card["version"], "stage": stage, "turn": turn,
            "plan": plan["id"] if plan and stage == "repeat" else ""}


def current_draft(drafts, key, expected):
    draft = drafts.get(key)
    return draft if draft and all(draft[k] == value for k, value in expected.items()) else {}


def update_draft(drafts, key, expected, form, *, answer_limit=4000, number_limit=64):
    draft = current_draft(drafts, key, expected)
    if form.get("session") != expected["session"] or form.get("draft_revision", "") != draft.get("revision", ""):
        raise ValueError("A draft changed in another tab. Reopen this question to recover it.")
    answer, number = form.get("answer", ""), form.get("number", "")
    if len(answer) > answer_limit or len(number) > number_limit:
        raise ValueError("Drafts allow up to 4,000 reasoning characters and 64 numeric characters.")
    revision = token()
    # Retain an empty revision as a tombstone so late autosaves cannot restore discarded text.
    drafts[key] = dict(expected, answer=answer, number=number, revision=revision)
    return revision


def revision_key(key, focus):
    return f"{key}/revision/{focus}"


def tutor_key(key):
    return f"{key}/tutor"


def discard_lesson(drafts, key):
    for slot in list(drafts):
        if slot in {key, tutor_key(key)} or slot.startswith(key + "/revision/"):
            drafts.pop(slot)


def has_drafts(drafts):
    return any(draft.get("answer") or draft.get("number") for draft in drafts.values())
