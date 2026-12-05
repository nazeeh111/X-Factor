"""Small, durable consultations confined to the existing research objective."""

import re


MODES = ("autonomous", "updates", "consult")
REQUEST = {
    "question": "What would you like the remaining measurement to tell you?",
    "choices": [
        {"id": "repeat", "label": "Repeat the first measurement to see how consistently it holds"},
        {"id": "new-case", "label": "Measure a second case to see whether the finding carries over"},
    ],
}


def mode(state):
    return state.get("involvement", "autonomous")


def waiting(state):
    if state["status"] == "active" and mode(state) == "consult":
        return state.get("pending_decision")
    return None


def bounded_text(text, limit):
    return isinstance(text, str) and 0 < len(text.strip()) <= limit and text.isprintable()


def proposal(value):
    if not isinstance(value, dict):
        return None
    question, choices = value.get("question"), value.get("choices")
    if not bounded_text(question, 320) or not isinstance(choices, list) or not 2 <= len(choices) <= 4:
        return None
    result = []
    for choice in choices:
        if not isinstance(choice, dict):
            return None
        identifier, label = choice.get("id"), choice.get("label")
        if (not isinstance(identifier, str) or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]{0,31}", identifier)
                or not bounded_text(label, 160)):
            return None
        result.append(dict(id=identifier, label=label.strip()))
    if (len({choice["id"] for choice in result}) != len(result)
            or len({choice["label"].casefold() for choice in result}) != len(result)):
        return None
    return dict(question=question.strip(), choices=result)


def offer(state, request_id, proposed, basis, matches, reconsidered=None):
    if reconsidered and all(proposed[key] == reconsidered[key] for key in ("question", "choices")):
        return
    for answer in state.get("operator_decisions", {}).values():
        if (not answer.get("expired") and proposed["question"] == answer["question"]
                and proposed["choices"] == answer["choices"] and matches(answer)):
            return
    state["pending_decision"] = dict(proposed, id=request_id + "-decision", basis=basis)


def current_answer(state):
    answers = state.get("operator_decisions", {})
    return next((answer for answer in reversed(answers.values())
                 if answer["attempt"] == len(state["history"]) and not answer.get("expired")), None)


def expire(state, matches):
    changed = False
    pending = waiting(state)
    if pending and not matches(pending):
        state.pop("pending_decision")
        changed = True
    answer = current_answer(state)
    if answer and not matches(answer):
        answer["expired"] = True
        changed = True
    return changed


def decide(state, decision_id, choice_id):
    """Return whether a choice was recorded and whether its continuation is still due."""
    answers = state.get("operator_decisions", {})
    if decision_id in answers:
        answer = answers[decision_id]
        if answer.get("expired"):
            raise ValueError("This operator choice expired after its research basis changed.")
        if answer["choice"]["id"] != choice_id:
            raise ValueError("This decision already has a different operator choice.")
        return False, answer["attempt"] == len(state["history"])
    pending = waiting(state)
    if not pending or pending["id"] != decision_id:
        raise ValueError("Decision ID does not match the pending research decision.")
    choice = next((option for option in pending["choices"] if option["id"] == choice_id), None)
    if choice is None:
        raise ValueError("Select one of the pending decision's choice IDs.")
    answers[decision_id] = dict(pending, choice=choice, attempt=len(state["history"]))
    state["operator_decisions"] = answers
    state.pop("pending_decision")
    return True, True


def answer_for_next_packet(state):
    if answer := current_answer(state):
        return {key: answer[key] for key in ("id", "question", "choice")}
    return None


def reconsider(state, decision_id=None):
    pending = waiting(state)
    if not pending or (decision_id is not None and pending["id"] != decision_id):
        raise ValueError("No matching pending decision to reconsider.")
    state["reconsideration"] = dict(attempt=len(state["history"]),
                                    decision={key: pending[key] for key in ("id", "question", "choices")})
    state.pop("pending_decision")


def reconsidered_for_next_packet(state):
    entry = state.get("reconsideration")
    if mode(state) == "consult" and entry and entry["attempt"] == len(state["history"]):
        return entry["decision"]
    return None
