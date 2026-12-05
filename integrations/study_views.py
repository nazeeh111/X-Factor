"""Server-rendered learner views. A question page receives no hidden solution or tutor packet."""

import json
from html import escape
from urllib.parse import quote

from integrations import learning, study_host_tutor, study_tutor
from integrations import study_lessons as lessons
from integrations import study_practice as recovery

NAMES = {
    "teachback": "Teach it back",
    "repair": "Practice one step",
    "compare": "Compare your reasoning",
    "waiting": "Scheduled recall",
    "recall": "Recall the finding",
    "transfer": "Try a new problem",
    "followup": "Practice a related problem",
    "complete": "Practice complete",
    "repeat_waiting": "Repeat practice scheduled",
    "repeat": "Repeat practice due",
}


def h(value):
    return escape(str(value), quote=True)


def page(base, title, content, section="desk", *, path="", checkpoint=""):
    links = "".join(
        f'<a href="{path}"' + (' aria-current="page"' if key == section else "") + f">{name}</a>"
        for path, key, name in [
            ("./", "desk", "Study desk"),
            ("history", "history", "History"),
            ("privacy", "privacy", "Privacy"),
        ]
    )
    update = ('<aside id="research-update" hidden role="status">The research record has changed. '
              '<a href="./" target="_blank" rel="noopener">Open current findings in a new tab</a></aside>') if checkpoint and path else ""
    connection = ('<p id="live-connection" role="status" hidden>Study is reconnecting to this run. '
                  'If the local server has stopped, reopen Study from your research project.</p>') if checkpoint else ""
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><base href="{h(base)}"><title>{h(title)} · X Factor</title><link rel="icon" href="mark.svg"><link rel="stylesheet" href="study.css"><script defer src="study_drafts.js"></script></head><body>
<a href="{h(base + path)}#main" class="skip">Skip to main content</a><header><div class="bar"><a class="brand" href="./"><img src="mark.svg" width="30" height="30" alt="">X Factor</a><nav aria-label="Study navigation">{links}</nav></div></header>
<main id="main" tabindex="-1" data-checkpoint="{h(checkpoint)}">{update}{content}{connection}</main></body></html>'''


def link(path, text, kind=""):
    return f'<a href="{h(path)}" class="{h(kind)}">{h(text)}</a>'


def form(action, content):
    return f'<form method="post" action="{h(action)}">{content}</form>'


def button(label, kind="primary"):
    return f'<button class="{h(kind)}">{h(label)}</button>'


def guard(version, turn, stage):
    return "".join(
        f'<input type="hidden" name="{name}" value="{h(value)}">'
        for name, value in [("version", version), ("turn", turn), ("stage", stage)]
    )


def home(objective, cards, blocked, events, now, saved, plans, drafts):
    rows = []
    for card in reversed(cards.values()):
        plan = recovery.current_plan(card, plans)
        stage, _, due = lessons.status(card, events, now, plan)
        tag = NAMES[stage] if stage != "waiting" else f"Recall due {lessons.when(due)}"
        if stage == "repeat_waiting":
            tag = f"Repeat due {lessons.when(due)}"
        draft = drafts.get(card["key"], {})
        if (draft.get("answer") or draft.get("number")) and draft.get("version") == card["version"] and draft.get("stage") == stage:
            tag += " · Draft available"
        title = (
            card["claim"]
            if stage not in {"waiting", "recall", "transfer", "followup", "repeat_waiting", "repeat"}
            else f"Finding from {card['label'].lower()}"
        )
        revised = any(e["lesson"] == card["key"] and e["version"] != card["version"] for e in events)
        change = " · Revised evidence" if revised else ""
        rows.append(f"""<li><div><small>{h(card["label"])} · {h(card["finding"]["status"])}{change}</small>
<h3>{link("study/" + card["key"], title)}</h3><span class="status">{h(tag)}</span></div>
{link("study/" + card["key"], "Open finding", "row-link")}</li>""")
    content = f'<h1>Study desk</h1><div class="grid"><section class="panel objective"><h2>Research question</h2><p class="display">{h(objective.strip())}</p></section>'
    privacy_note = "Saved on this device" if saved else "In memory for this session"
    content += f'<aside class="panel aside"><h2>Your practice</h2><p>{len(events)} recorded response{"" if len(events) == 1 else "s"}</p><p class="muted">{privacy_note}.</p>{link("privacy", "Manage history")}</aside></div>'
    content += '<section class="section" id="checked-findings" aria-live="polite"><h2>Checked findings</h2>'
    content += (
        '<ul class="findings">' + "".join(rows) + "</ul>"
        if rows
        else "<p>Waiting for a checked finding. New findings appear here automatically when the researcher verifies a certificate against registered evidence.</p>"
    )
    if blocked:
        content += "<details><summary>Findings awaiting a check (" + str(len(blocked)) + ")</summary><ul>"
        content += (
            "".join(f"<li><strong>{h(label)}</strong> · {h(reason)}</li>" for label, reason in blocked)
            + "</ul></details>"
        )
    return "Study desk", content + "</section>", "desk"


def comparison(card):
    change = card["correction"]
    if not change:
        return ""
    before, after = (change[key] for key in ("before", "after"))
    summaries = []
    for label, record in [("Earlier assessment", before), ("Current assessment", after)]:
        check = record["finding"]
        summaries.append(
            f"<dt>{label}</dt><dd>{h(check.get('verified_claim') or check['detail'])} "
            f"<small>state.json{h(learning.state_anchor(record['locator']))}</small></dd>"
        )
    return '<section class="section"><h2>What changed</h2><dl>' + "".join(summaries) + "</dl></section>"


def source(card, field=None):
    check = card["finding"]
    detail = "" if check["detail"] == card["claim"] else f"<p>{h(check['detail'])}</p>"
    fields = "".join(
        f"<dt>{h(name)}</dt><dd><code>{h(value)}</code></dd>"
        for name, value in check["evidence_sha256"].items()
    )
    cert = json.dumps(card["certificate"], ensure_ascii=False, indent=2)
    assumptions = check.get("assumptions")
    premises = (
        "<h2>Recorded assumptions</h2><pre>"
        + h(json.dumps(assumptions, ensure_ascii=False, indent=2))
        + "</pre>"
        if assumptions
        else ""
    )
    worked = learning.worked_example(check, card["certificate"])
    steps = "<h2>Worked example</h2><p>" + h(worked) + "</p>" if worked else ""
    focus = ""
    if field is not None:
        value = lessons.certificate_value(card, field)
        focus = (f'<section class="panel reading" id="field"><h2>Certificate field</h2>'
                 f'<code>{h(field or study_host_tutor.ROOT_FIELD)}</code>'
                 f'<pre>{h(json.dumps(value, ensure_ascii=False, indent=2))}</pre></section>')
    content = f"""{link("study/" + card["key"], "Back to the finding", "back")}<h1>Checker record</h1>{focus}
<p class="meta">{h(card["label"])} · {h(card["scope"])} · {h(check["status"])}</p><p class="display">{h(card["claim"])}</p>{detail}{premises}{steps}
{comparison(card)}<h2 id="certificate">Submitted certificate</h2><pre>{h(cert)}</pre><h2>Evidence version</h2>
<dl><dt>Checkpoint</dt><dd><code>{h(card["record"])}</code></dd><dt>Lesson fingerprint</dt><dd><code>{h(card["version"])}</code></dd>{fields}</dl>"""
    return "Checker record", content, "desk"


def quantity_figure(card, item):
    """Render a comparison of checked nonnegative quantities during extra practice."""
    figure = (item or {}).get("figure")
    if figure is None and lessons.route_example(card):
        cert = card["certificate"]
        route, labels = cert["route"], cert["labels"]
        if (isinstance(route, list) and 2 <= len(route) <= 12 and isinstance(labels, dict)
                and all(isinstance(n, str) and type(labels.get(n)) is int for n in route)):
            figure = {"caption": "Change in potential along the submitted route", "unit": "cost units",
                      "values": [[n, labels[n] - labels[route[0]]] for n in route]}
    if not isinstance(figure, dict):
        return ""
    caption, unit, rows = (figure.get(k) for k in ("caption", "unit", "values"))
    if not (isinstance(caption, str) and 0 < len(caption) <= 240 and isinstance(unit, str)
            and 0 < len(unit) <= 60 and isinstance(rows, list) and 2 <= len(rows) <= 12):
        return ""
    for row in rows:
        if (not isinstance(row, list) or len(row) != 2 or not isinstance(row[0], str)
                or not 0 < len(row[0]) <= 80 or type(row[1]) not in (int, float)
                or not 0 <= row[1] <= 10**15):
            return ""
    top = max(row[1] for row in rows) or 1
    bars = "".join(f'<tr><th scope="row">{h(label)}</th><td><meter aria-hidden="true" min="0" '
                   f'max="{top}" value="{value}"></meter></td><td>{value}</td></tr>' for label, value in rows)
    return (f'<details><summary>Show a visual comparison</summary><table class="quantities">'
            f'<caption>{h(caption)} ({h(unit)})</caption><tbody>{bars}</tbody></table></details>')


def draft_form(key, action, hidden, controls, draft, persist_drafts, writing="Unsubmitted answers"):
    lifetime = "on this device" if persist_drafts else "while this local server runs"
    message = "Draft recovered" if draft.get("answer") or draft.get("number") else "No draft yet"
    return (
        f'<form method="post" action="{h(action)}/{h(key)}" data-draft="draft/{h(key)}" autocomplete="off">'
        + hidden + controls
        + f'<input type="hidden" name="draft_revision" value="{h(draft.get("revision", ""))}">'
        f'<div hidden data-draft-controls><p>{writing} are autosaved {lifetime}. '
        f'<span role="status">{message}.</span></p>'
        '<button type="button" data-discard>Discard draft</button></div></form>'
    )


def tutor_feedback(card, event, followup, hidden, persist_drafts, scope, drafts):
    rows = lessons.response_tutor_rules(card, event, followup)
    if not rows:
        return ""
    revision = event.get("tutor_revision")
    if type(revision) is int and 0 <= revision < len(rows):
        return ('<section class="panel"><h2>Check your revised reasoning</h2><p>'
                + h(rows[revision]["question"]) + '</p><p>' + h(rows[revision]["worked_answer"])
                + '</p></section>')

    matched = study_tutor.select(rows, event["answer"])
    options = []
    for index, row in enumerate(rows):
        field = row["certificate_pointer"]
        evidence = link("source/" + card["key"] + "?field=" + quote(field, safe="")
                        + "&version=" + card["version"] + "#field", "Inspect certificate field " + field)
        draft = recovery.current_draft(drafts, recovery.revision_key(card["key"], index), scope)
        controls = (f'<label for="revise-{index}">Your revised reasoning</label>'
                    f'<textarea id="revise-{index}" name="answer" rows="4" maxlength="4000" required>{h(draft.get("answer", ""))}</textarea>'
                    f'<button class="primary" name="focus" value="{index}">Compare revised reasoning</button>')
        body = '<p>' + h(row["question"]) + "</p><p>" + evidence + "</p>"
        body += draft_form(card["key"], "revise",
                           hidden + f'<input type="hidden" name="draft_focus" value="{index}">',
                           controls, draft, persist_drafts)
        if matched and index == matched[0]:
            options.append((index, '<details open><summary>' + h(row["focus"]) + '</summary>'
                            + '<p>Your response mentions “' + h(matched[1]) + '”.</p>' + body + '</details>'))
        else:
            open_draft = " open" if draft.get("answer") else ""
            options.append((index, f'<details{open_draft}><summary>' + h(row["focus"]) + '</summary>' + body + '</details>'))
    notice = "" if matched else "<p>The tutor found no single focus. Choose what you want to examine.</p>"
    if matched:
        options.sort(key=lambda option: option[0] != matched[0])
    return ('<section class="panel"><h2>Follow up on your reasoning</h2>' + notice
            + "".join(body for _, body in options) + "</section>")


def plan_controls(key, hidden, plan, current):
    choices = "".join(
        f'<option value="{days}"' + (' selected' if days == (current or {}).get("days", 7) else "")
        + f'>Every {days} days</option>'
        for days in recovery.INTERVALS
    )
    revision = f'<input type="hidden" name="plan" value="{h((plan or {}).get("id", ""))}">'
    label = "Change practice schedule" if current else "Schedule repeat practice"
    return '<section class="section"><h2>Repeat practice</h2>' + form(
        "schedule/" + key,
        hidden + revision + '<label for="days">Practice interval</label><select id="days" name="days">'
        + choices + "</select>" + button(label),
    ) + (form("cancel/" + key, revision + button("Cancel repeat practice", "secondary")) if current else "") + "</section>"


def tutor_preview(card, scope, data, payload, token, program, draft):
    key = card["key"]
    hidden = guard(card["version"], scope["turn"], scope["stage"])
    hidden += "".join(f'<input type="hidden" name="{name}" value="{h(value)}">'
                      for name, value in (("session", scope["session"]), ("send", token),
                                          ("pointer", data["certificate_pointer"] or study_host_tutor.ROOT_FIELD),
                                          ("draft_revision", draft.get("revision", ""))))
    title = "Review what the tutor receives"
    content = (link("study/" + key, "Back to comparison", "back")
               + f'<h1>{title}</h1><p>Send the text below once to <code>{h(program)}</code>. '
               'The configured command may use an external service. Continue only if you want to share these details.</p>'
               + f'<pre class="answer">{h(payload.decode())}</pre>'
               + form("tutor/" + key, hidden
                      + f'<textarea name="question" hidden>{h(data["question"])}</textarea>'
                      + button("Send these details once")))
    return title, content, "desk"


def finding_path(card, page="study"):
    return page + "/" + card["key"] + "?version=" + card["version"]


def chat_question(card, scope, draft, persist_drafts):
    hidden = guard(card["version"], scope["turn"], scope["stage"])
    hidden += f'<input type="hidden" name="session" value="{h(scope["session"])}">'
    title = "Ask in your research chat"
    body = (link(finding_path(card), "Back to the finding", "back") + f'<h1>{title}</h1>'
            + '<p>Choose a question and a certificate field. You can review the message before pasting it into your chat.</p>'
            + tutor_question_form(card, hidden, draft, persist_drafts))
    return title, body, "desk"


def chat_preview(card, payload):
    title = "Review your chat message"
    body = (link(finding_path(card, "question"), "Edit question", "back") + f'<h1>{title}</h1>'
            + '<p>Copy this message and paste it into your research conversation when you want to share it.</p>'
            + '<label for="chat-message">Question and checked evidence</label>'
            + f'<textarea id="chat-message" rows="15" readonly>{h(payload.decode())}</textarea>'
            + '<button type="button" id="copy-chat-message" hidden>Copy message</button> <span id="copy-status" role="status"></span>'
            + '<p>' + link(finding_path(card), "Back to the finding") + '</p>')
    return title, body, "desk"


def host_tutor_panel(card, hidden, result, draft, persist_drafts):
    if not study_host_tutor.available(card):
        return ""
    key = card["key"]
    content = '<section class="panel"><h2>Ask the configured tutor</h2>'
    if result is not None:
        answer = result[0]
        if answer:
            field = answer["certificate_pointer"]
            name = field or study_host_tutor.ROOT_FIELD
            target = "source/" + key + "?field=" + quote(field, safe="") + "&version=" + card["version"] + "#field"
            content += ('<h3>Tutor reply</h3><p>Compare this explanation with the checked record.</p>'
                        + '<p class="answer">' + h(answer["explanation"]) + '</p><p>'
                        + link(target, "Inspect certificate field " + name) + '</p><h3>Check your understanding</h3>'
                        + '<p id="tutor-check-question" class="answer">' + h(answer["check_question"]) + '</p>'
                        + f'<button type="button" class="secondary" id="answer-tutor-check" hidden '
                          f'data-field="{h(name)}">Answer this check</button>')
        else:
            content += '<p role="status">The tutor could not reply. Try again or use the worked comparison.</p>'
    return (content + '<p>Your submitted reasoning stays here. You can choose what to share with the tutor.</p>'
            + tutor_question_form(card, hidden, draft, persist_drafts) + '</section>')


def tutor_question_form(card, hidden, draft, persist_drafts):
    key = card["key"]
    options = "".join(f'<option value="{h(field)}"></option>' for field in study_host_tutor.fields(card))
    controls = (f'<label for="tutor-question">Your question</label><textarea id="tutor-question" name="question" '
                f'rows="3" maxlength="{study_host_tutor.QUESTION_LIMIT}" required>{h(draft.get("answer", ""))}</textarea>'
                '<label for="tutor-field">Certificate field to share</label>'
                f'<input id="tutor-field" name="pointer" list="tutor-fields" value="{h(draft.get("number", ""))}" '
                'aria-describedby="tutor-field-help" maxlength="256" spellcheck="false" required>'
                '<small id="tutor-field-help">Choose a suggestion or enter a JSON Pointer such as '
                '<code>/labels/T</code>. Use <code>$</code> for a scalar certificate. '
                'Within keys, write <code>~1</code> for <code>/</code> and <code>~0</code> for <code>~</code>. '
                + link("source/" + key + "#certificate", "Browse the certificate") + '</small>'
                '<datalist id="tutor-fields">' + options + '</datalist>' + button("Review what to share", "secondary"))
    return draft_form(key, "tutor", hidden + '<input type="hidden" name="draft_tutor" value="yes">',
                      controls, draft, persist_drafts, writing="Unsubmitted tutor questions")


def study(card, stage, last, due, turn, plan, draft, saved, persist_drafts, scope, drafts,
          configured_tutor=False, tutor_result=None):
    title = NAMES[stage]
    key = card["key"]
    content = (
        link("./", "All findings", "back")
        + f'<p class="meta">{h(card["label"])} · {h(card["scope"])}</p><h1>{title}</h1>'
    )
    hidden = guard(card["version"], turn, stage)
    hidden += f'<input type="hidden" name="session" value="{h(scope["session"])}">'
    current = plan if plan and plan["version"] == card["version"] else None
    if current and stage == "repeat":
        hidden += f'<input type="hidden" name="occurrence" value="{h(current["id"])}">'
    if stage == "repeat_waiting":
        content += f"<p>Return on or after <strong>{h(lessons.when(due))}</strong> for another recall and application exercise.</p>"
    if stage in {"complete", "repeat_waiting", "repeat"}:
        if not saved:
            content += '<p>This schedule lasts until the local server stops. ' + link("privacy", "Save history in Privacy") + ' to keep it for a future launch.</p>'
        content += plan_controls(key, hidden, plan, current)
    resume = '<button name="rating" value="retry_transfer">Return to the original problem</button>'
    item = lessons.followup(card, last) if stage in {"compare", "followup"} else None
    evidence = ""
    if item:
        field = item["certificate_pointer"]
        evidence = link("source/" + key + "?field=" + quote(field, safe="") + "&version=" + card["version"] + "#field",
                        "Inspect certificate field " + field)
    if stage == "waiting":
        content += f"<p>Return on or after <strong>{h(lessons.when(due))}</strong> to reconstruct this finding from memory.</p><p>Recall opens 24 hours after your reflection. Save your history in Privacy to resume after closing the app.</p>"
    elif stage == "repeat_waiting":
        pass
    elif stage == "complete":
        content += (
            "<p>You recorded a teach-back, delayed recall and a response to a different problem.</p>"
            + link("history", "View your practice history")
        )
    elif stage == "compare":
        if last["stage"] == "followup":
            worked = item["worked_answer"] if item else "The follow-up is no longer available for this receipt."
        else:
            _, worked = lessons.exercise(card, last["stage"])
        content += (
            '<div class="grid"><section class="panel"><h2>Your response</h2><p class="answer">'
            + h(last["answer"])
            + "</p></section>"
        )
        if last.get("requested_tutor") is True:
            content += ('<section class="panel"><details><summary>Show worked comparison</summary><p>'
                        + h(worked) + "</p></details></section></div>")
        else:
            content += '<section class="panel"><h2>Worked comparison</h2><p>' + h(worked) + "</p></section></div>"
        content += tutor_feedback(card, last, item if last["stage"] == "followup" else None,
                                  hidden, persist_drafts, scope, drafts)
        if configured_tutor:
            tutor_draft = recovery.current_draft(drafts, recovery.tutor_key(key), scope)
            content += host_tutor_panel(card, hidden, tutor_result, tutor_draft, persist_drafts)
        if "numeric_match" in last:
            match = "matches" if last["numeric_match"] else "differs from"
            # Earlier study records stored the route time under a unit-specific field.
            number = last.get("number", last.get("minutes"))
            label = last.get("numeric_label", "Time in whole minutes")
            content += f"<p>{h(label)} · {h(number)} {match} the expected value. The numeric check covers this value only.</p>"
        if item and last["stage"] == "transfer":
            content += '<p>' + h(item["observation"]) + " " + evidence + '</p>'
        elif item:
            content += '<p>' + evidence + '</p>'
        content += "<p>How does your reasoning compare?</p>"
        options = (
            '<button class="primary" name="rating" value="ready">My reasoning matches</button>'
            if last.get("numeric_match") is not False
            else ""
        )
        if item and last["stage"] == "transfer":
            options += '<button class="primary" name="rating" value="followup">Try a related problem</button>'
        options += '<button name="rating" value="revisit">Practice again</button>'
        if last["stage"] == "followup" and last.get("numeric_match") is False:
            options += resume
        content += form("reflect/" + key, hidden + '<div class="actions">' + options + "</div>")
    else:
        if stage in {"repair", "teachback"}:
            finding = card["finding"]
            detail = "" if card["claim"] == finding["detail"] else "<p>" + h(finding["detail"]) + "</p>"
            content += f'<section class="panel reading"><h2>Checked result</h2><p class="display">{h(card["claim"])}</p>{detail}{link("source/" + key, "Inspect checker record")}</section>{comparison(card)}'
        question = item["question"] if item else lessons.exercise(card, stage)[0]
        number = ""
        check = lessons.numeric_check(card, stage, item)
        if check:
            number = f'<label for="number">{h(check[0])}</label><input id="number" name="number" type="text" inputmode="decimal" maxlength="64" value="{h(draft.get("number", ""))}" required>'
        tutor = ""
        if lessons.tutor_rules(card, stage, item):
            tutor = ('<label><input type="checkbox" name="tutor" value="yes"> '
                     'Ask a follow-up about my reasoning</label>')
        content += '<section class="exercise"><h2>Your turn</h2><p class="question">' + h(question) + "</p>"
        if stage == "repair":
            item = lessons.authored(card, stage)
            hint = (item or {}).get("hint")
            if isinstance(hint, str) and 0 < len(hint.strip()) <= 4000:
                content += "<details><summary>Show a hint</summary><p>" + h(hint) + "</p></details>"
            content += quantity_figure(card, item)
        controls = (
            number
            + f'<label for="answer">Your reasoning</label><textarea id="answer" name="answer" rows="4" maxlength="4000" required>{h(draft.get("answer", ""))}</textarea>'
            + tutor
            + button("Compare my response")
        )
        content += draft_form(key, "answer", hidden, controls, draft, persist_drafts) + "</section>"
        if stage == "followup":
            content += form("reflect/" + key, hidden + resume)
    if not configured_tutor and stage in study_host_tutor.CHAT_STAGES and study_host_tutor.available(card):
        content += '<p>' + link(finding_path(card, "question"), "Ask in your research chat") + '</p>'
    return title, content, "desk"


def history(cards, events):
    content = "<h1>Practice history</h1>"
    if not events:
        content += "<p>Your first response will appear here with its evidence version.</p>" + link(
            "./", "Choose a finding"
        )
    for event in reversed(events):
        card = cards.get(event["lesson"])
        current = card is not None and card["version"] == event["version"]
        label = NAMES[event["stage"]]
        version = "Current" if current else "Historical · evidence changed or was withdrawn"
        reflection = {"ready": "Self-reported match", "revisit": "Requested more practice",
                      "followup": "Chose a related problem",
                      "retry_transfer": "Returned to the original problem"}.get(
            event.get("reflection"), "Awaiting reflection"
        )
        content += f"""<details class="event"><summary>{h(label)}<span>{h(lessons.when(event["answered_at"]))} · {version}</span></summary><p>{h(event["question"])}</p>
<p class="answer">{h(event["answer"])}</p><p>{h(reflection)}</p><small>{h(event["source"])} · <code>{h(event["version"][:12])}</code></small></details>"""
    return "Practice history", content, "history"


def privacy(saved, events, plans, drafts, persist_drafts):
    mode = "Saved on this device" if saved else "Session only"
    count = len(events)
    explanation = (
        "Responses and self-ratings are saved in an owner-only file inside this run."
        if saved
        else "Responses and self-ratings stay in memory until the local server stops. Saving lets you return for delayed recall."
    )
    content = f'<h1>Privacy</h1><section class="panel reading"><h2>{mode}</h2><p>{explanation}</p>'
    if not saved:
        content += form(
            "save", '<input type="hidden" name="consent" value="yes">'
            '<label><input type="checkbox" name="persist_drafts" value="yes"> Also save unfinished drafts on this device</label>'
            + button("Save history on this device")
        )
    content += f'</section><section class="section"><h2>Your study history</h2><p>{count} response{"" if count == 1 else "s"}. An export includes written answers, self-ratings, dates, evidence versions and practice schedules.</p>'
    content += form(
        "export",
        '<input type="hidden" name="download" value="yes">' + button("Download history", "secondary"),
    )
    if plans:
        content += "<h3>Practice schedules</h3>"
        for key, plan in plans.items():
            content += (
                f"<p>{link('study/' + key, 'Finding ' + key)} · Every {plan['days']} days · "
                f"{h(lessons.when(plan['due']))} · Evidence <code>{h(plan['version'][:12])}</code></p>"
                + form("cancel/" + key, f'<input type="hidden" name="plan" value="{h(plan["id"])}">'
                       + button("Cancel this schedule", "secondary"))
            )
    content += ('<h3>Unfinished drafts</h3><p>Draft recovery works in this study desk. '
                'Drafts are excluded from downloads. Anyone with access to the app URL or your account can read them.</p>')
    if saved:
        setting = "no" if persist_drafts else "yes"
        label = "Keep drafts in this session only" if persist_drafts else "Save drafts on this device"
        content += form("draft-setting", f'<input type="hidden" name="enabled" value="{setting}">'
                        + button(label, "secondary"))
    if recovery.has_drafts(drafts):
        content += form("discard-drafts", '<input type="hidden" name="confirm" value="discard">'
                        + button("Discard all unfinished drafts", "secondary"))
    if count or saved or plans or drafts:
        content += "<details><summary>Erase study history</summary><p>Erase study responses, schedules and unfinished drafts for this run and return to session-only mode. Copies you downloaded stay on your device.</p>"
        content += (
            form(
                "erase",
                '<input type="hidden" name="confirm" value="erase">'
                + button("Erase my study history", "secondary"),
            )
            + "</details>"
        )
    return "Privacy", content + "</section>", "privacy"


def problem(message):
    return (
        "Study unavailable",
        "<h1>Study unavailable</h1><p>" + h(message) + "</p>" + link("./", "Return to the study desk"),
        "desk",
    )
