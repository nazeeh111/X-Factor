"""Server-rendered learner views. A question page receives no hidden solution or tutor packet."""

import json
from html import escape
from urllib.parse import quote

from integrations import learning
from integrations import study_lessons as lessons

NAMES = {
    "teachback": "Teach it back",
    "repair": "Practice one step",
    "compare": "Compare your reasoning",
    "waiting": "Scheduled recall",
    "recall": "Recall the finding",
    "transfer": "Try a new problem",
    "followup": "Practice a related problem",
    "complete": "Practice complete",
}


def h(value):
    return escape(str(value), quote=True)


def page(base, title, content, section="desk", *, path=""):
    links = "".join(
        f'<a href="{path}"' + (' aria-current="page"' if key == section else "") + f">{name}</a>"
        for path, key, name in [
            ("./", "desk", "Study desk"),
            ("history", "history", "History"),
            ("privacy", "privacy", "Privacy"),
        ]
    )
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><base href="{h(base)}"><title>{h(title)} · X Factor</title><link rel="icon" href="mark.svg"><link rel="stylesheet" href="study.css"></head><body>
<a href="{h(base + path)}#main" class="skip">Skip to main content</a><header><div class="bar"><a class="brand" href="./"><img src="mark.svg" width="30" height="30" alt="">X Factor</a><nav aria-label="Study navigation">{links}</nav></div></header>
<main id="main" tabindex="-1">{content}</main></body></html>'''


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


def home(objective, cards, blocked, events, now, saved):
    rows = []
    for card in reversed(cards.values()):
        stage, _, due = lessons.status(card, events, now)
        tag = NAMES[stage] if stage != "waiting" else f"Recall due {lessons.when(due)}"
        title = (
            card["claim"]
            if stage not in {"waiting", "recall", "transfer", "followup"}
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
    content += '<section class="section"><h2>Checked findings</h2>'
    content += (
        '<ul class="findings">' + "".join(rows) + "</ul>"
        if rows
        else "<p>No findings are ready. Study becomes available when the run has a checked certificate with registered evidence.</p>"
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
        focus = (f'<section class="panel reading" id="field"><h2>Certificate field</h2><code>{h(field)}</code>'
                 f'<pre>{h(json.dumps(value, ensure_ascii=False, indent=2))}</pre></section>')
    content = f"""{link("study/" + card["key"], "Back to the finding", "back")}<h1>Checker record</h1>{focus}
<p class="meta">{h(card["label"])} · {h(card["scope"])} · {h(check["status"])}</p><p class="display">{h(card["claim"])}</p>{detail}{premises}{steps}
{comparison(card)}<h2>Submitted certificate</h2><pre>{h(cert)}</pre><h2>Evidence version</h2>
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


def study(card, stage, last, due, turn):
    title = NAMES[stage]
    key = card["key"]
    content = (
        link("./", "All findings", "back")
        + f'<p class="meta">{h(card["label"])} · {h(card["scope"])}</p><h1>{title}</h1>'
    )
    hidden = guard(card["version"], turn, stage)
    resume = '<button name="rating" value="retry_transfer">Return to the original problem</button>'
    item = lessons.followup(card, last) if stage in {"compare", "followup"} else None
    evidence = ""
    if item:
        field = item["certificate_pointer"]
        evidence = link("source/" + key + "?field=" + quote(field, safe="") + "&version=" + card["version"] + "#field",
                        "Inspect certificate field " + field)
    if stage == "waiting":
        content += f"<p>Return on or after <strong>{h(lessons.when(due))}</strong> to reconstruct this finding from memory.</p><p>Recall opens 24 hours after your reflection. Save your history in Privacy to resume after closing the app.</p>"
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
        content += '<section class="panel"><h2>Worked comparison</h2><p>' + h(worked) + "</p></section></div>"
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
            number = f'<label for="number">{h(check[0])}</label><input id="number" name="number" type="text" inputmode="decimal" maxlength="64" required>'
        content += '<section class="exercise"><h2>Your turn</h2><p class="question">' + h(question) + "</p>"
        if stage == "repair":
            item = lessons.authored(card, stage)
            hint = (item or {}).get("hint")
            if isinstance(hint, str) and 0 < len(hint.strip()) <= 4000:
                content += "<details><summary>Show a hint</summary><p>" + h(hint) + "</p></details>"
            content += quantity_figure(card, item)
        controls = (
            number
            + '<label for="answer">Your reasoning</label><textarea id="answer" name="answer" rows="4" maxlength="4000" required></textarea>'
            + button("Compare my response")
        )
        content += form("answer/" + key, hidden + controls) + "</section>"
        if stage == "followup":
            content += form("reflect/" + key, hidden + resume)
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


def privacy(saved, events):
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
            "save", '<input type="hidden" name="consent" value="yes">' + button("Save history on this device")
        )
    content += f'</section><section class="section"><h2>Your study history</h2><p>{count} response{"" if count == 1 else "s"}. An export includes your written answers, self-ratings, dates and evidence versions.</p>'
    content += form(
        "export",
        '<input type="hidden" name="download" value="yes">' + button("Download history", "secondary"),
    )
    if count or saved:
        content += "<details><summary>Erase study history</summary><p>Erase all study responses for this run and return to session-only mode. Copies you downloaded stay on your device.</p>"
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
