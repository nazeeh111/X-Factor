"""Export a single committed investigation as a standalone HTML notebook."""

import argparse
import json
import sys
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import research_policy
import xfactor
from integrations import learning

STYLE = """
:root { color-scheme: dark; --ink: #f8f4e9; --muted: #d7e3e4; --accent: #f5cd80; --line: #789199; }
* { box-sizing: border-box; }
body { margin: 0; background: #101f29; color: var(--muted); font: 1.0625rem/1.6 system-ui, sans-serif; }
header, main { max-width: 47rem; margin-inline: auto; padding-inline: 1rem; }
header { padding-block: 2.5rem 1.25rem; border-bottom: 1px solid var(--line); }
main { padding-bottom: 3rem; }
h1, h2, h3 { color: var(--ink); line-height: 1.2; }
h1, h2 { font-family: Georgia, serif; font-weight: 400; }
h1 { font-size: clamp(2rem, 8vw, 3.5rem); margin: .25em 0; }
h2 { font-size: 1.8rem; margin-top: 1.5em; }
h3 { font-size: 1.125rem; }
p, li, dd, summary, code { overflow-wrap: anywhere; }
p, dd { white-space: pre-wrap; }
a, summary { color: var(--accent); }
a { text-underline-offset: .2em; }
:focus-visible { outline: 3px solid var(--accent); outline-offset: 4px; }
a:focus-visible { outline-offset: 1px; }
:target { scroll-margin-block: 1rem; outline: 2px solid var(--accent); outline-offset: 4px; }
nav ul { display: flex; flex-wrap: wrap; list-style: none; gap: .35rem 1.25rem; padding: 0; }
nav a, summary { padding-block: .4rem; display: inline-block; }
summary { display: list-item; cursor: pointer; }
article, aside { border-top: 1px solid var(--line); padding-block: .5rem; }
dt { font-weight: 700; color: var(--ink); }
dd { margin: 0 0 .75rem; }
.skip { position: absolute; left: 1rem; top: -5rem; background: #101f29; }
.skip:focus { top: 1rem; }
@media print {
  :root { color-scheme: light; --ink: #000; --muted: #222; --accent: #222; }
  body, .skip { background: white; }
  article { break-inside: avoid; }
}
"""


def e(value):
    return escape(str(value))


def field(label, value):
    if value:
        return f"<dt>{e(label)}</dt><dd>{e(value)}</dd>"
    return ""


def items(values):
    if values:
        return "<ul>" + "".join(f"<li>{e(value)}</li>" for value in values) + "</ul>"
    return ""


def source_location(url):
    """Display a public identifier without exposing URL credentials or local paths."""
    if not isinstance(url, str):
        return ""
    try:
        parts = urlsplit(url)
        host = parts.hostname
        if (parts.scheme not in {"http", "https"} or not host or "." not in host
                or parts.username is not None or parts.password is not None):
            return ""
        return f"{parts.scheme}://{host}{parts.path}"
    except (TypeError, ValueError, UnicodeError):
        return ""


def source_note(source, index):
    if isinstance(source, str):
        detail = field("Recorded location", source_location(source))
        title = f"Source {index}"
    elif isinstance(source, dict):
        detail = (
            field("Recorded location", source_location(source.get("url", "")))
            + field("Date or version", source.get("version") or source.get("checked_on"))
            + field("Accessed", source.get("accessed_on"))
            + field("Recorded observation", source.get("observation") or source.get("status"))
        )
        title = source.get("title") or f"Source {index}"
    else:
        return ""
    return f"<p><strong>{e(title)}</strong></p><dl>{detail}</dl>"


def assessment_html(assessment, number):
    phase = assessment["phase"].title()
    text = (
        f"<p>{e(phase)} assessment recorded {e(assessment['recorded_on'])}. "
        "Source coverage was reported by the research model.</p><dl>"
        + field("Search scope", assessment["scope"])
        + field("Candidate assessed", assessment.get("candidate"))
    )
    for area, entry in assessment["coverage"].items():
        text += field(area.title(), f"{entry['status'].replace('_', ' ')} · {entry['detail']}")
    text += "</dl>"
    for index, source in enumerate(assessment["sources"], 1):
        text += f'<div id="source-{number}-{index}">{source_note(source, index)}</div>'
    return text


def check_html(check):
    if check.get("needs_recheck"):
        return "<p>Unresolved. A recorded verification input changed or could not be read.</p>"
    summary = (
        f"<p><strong>{e(check['status'].capitalize())}.</strong> {e(check['detail'])}</p>"
        + f"<dl>{field('Checker statement', check.get('verified_claim'))}</dl>"
    )
    fingerprints = check.get("evidence_sha256", {})
    if fingerprints:
        summary += "<details><summary>Verification input fingerprints</summary><dl>"
        for number, (name, digest) in enumerate(fingerprints.items(), 1):
            summary += field(f"Input {number} · {Path(name).name}", f"SHA-256 {digest}")
        summary += "</dl></details>"
    return summary


def lesson_html(objective, check, response, label, teaching=None):
    intuition, prompt, test, answer = learning.exercise(objective, check, response)
    suggestions = learning.note(teaching)
    extra = (
        field("Model suggestion for intuition", suggestions.get("intuition"))
        + field("Model suggestion for practice", suggestions.get("self_explanation"))
        + field("Model suggestion for a test", suggestions.get("next_test"))
    )
    return (
        f"<details><summary>{e(label)}</summary><dl>"
        + field("Intuition", intuition)
        + field("Explain it yourself", prompt)
        + field("Next test", test)
        + extra
        + f"</dl><details><summary>Reveal worked guidance</summary><p>{e(answer)}</p>"
        + f"<dl>{field('Model suggestion for an answer', suggestions.get('answer'))}</dl>"
        + "</details></details>"
    )


def decision_html(change, number, history, assessed_sources, practice):
    evidence = []
    for ref in change["evidence"]:
        if type(ref) is int and 1 <= ref < number:
            anchor, title = f"attempt-{ref}", f"Attempt {ref}"
            check = history[ref - 1]["check"]
            context = f"Checker at that attempt · {check['status']}. {check['detail']}"
        elif isinstance(ref, str) and ref in assessed_sources:
            anchor, source = assessed_sources[ref]
            title = source["title"]
            observation = source.get("observation") or source.get("status")
            context = f"Model-reported source observation · {observation}" if observation else ""
        else:
            continue
        detail = f"<p>{e(learning.excerpt(context, 500))}</p>" if practice and context else ""
        evidence.append(f'<li><a href="#{anchor}">{e(title)}</a>{detail}</li>')
    references = "<ul>" + "".join(evidence) + "</ul>" if evidence else ""
    record = (
        "<dl>"
        + field("Transition", f"{change['previous'].capitalize()} → {change['mode']}")
        + field("Reason", change["rationale"])
        + field("Next test", change["next_test"])
        + "</dl>"
    )
    heading = f'<h3 id="decision-{number}" tabindex="-1">Change of approach</h3>'
    if not practice or not references:
        return heading + record + references
    if change["previous"] == "focused":
        question = "Which assumption or method would you change given the cited evidence?"
    else:
        question = "Which precise claim or special case would you test given the cited evidence?"
    return (
        heading + "<p>Read what this decision cited.</p>" + references
        + f"<p>{question} What result would distinguish your proposal from the previous approach?</p>"
        + "<details><summary>Compare with the recorded research decision</summary>"
        + record + "</details>"
    )


def render(state, check, exported_at):
    history = state["history"]
    pathway, intake, pending_novelty, _ = research_policy.current(state)
    count = len(history)
    scope = state.get("config", {}).get("brief") or state.get("model_brief") or {}
    status = "Needs recheck" if (check or {}).get("needs_recheck") else state["status"].capitalize()
    recap = learning.at_end(state) and status in {"Verified", "Exhausted", "Needs recheck"} and check
    recorded = xfactor.recorded_check(state)
    rechecks = {}
    latest_recheck = None
    for index, record in enumerate(state.get("rechecks", []), 1):
        rechecks.setdefault(record["attempt"], []).append((index, record["check"]))
        if record["check"] is recorded and record["attempt"] == count:
            latest_recheck = index
    navigation = ['<li><a href="#question">Question</a></li>', '<li><a href="#finding">Assessment</a></li>']
    if count:
        navigation.append('<li><a href="#history">Attempt history</a></li>')
    if recap:
        navigation.append('<li><a href="#recap">Learning recap</a></li>')

    body = [
        '<a class="skip" href="#question">Skip to the research question</a><header>',
        "<h1>Research notebook</h1>",
        (f"<p>{e(status)} · {count} of {e(state['steps'])} attempts committed<br>"
        f"Exported <time datetime=\"{e(exported_at.isoformat())}\">"
        f"{e(exported_at.strftime('%Y-%m-%d %H:%M UTC'))}</time></p>"),
        '<nav aria-label="Notebook sections"><ul>' + "".join(navigation) + "</ul></nav></header>",
        '<main><section aria-labelledby="question"><h2 id="question" tabindex="-1">Research question</h2>',
        f"<p>{e(state['objective'])}</p>",
    ]
    if isinstance(scope, dict) and scope:
        label = "Configured scope" if state["config"].get("brief") else "Model-reported scope"
        body += [
            f"<h3>{label}</h3><dl>",
            field("Statement", scope.get("statement")),
            field("Recorded prior status", scope.get("prior_status")),
            field("As of", scope.get("as_of")),
            "</dl>",
        ]
        for key, title in (("assumptions", "Assumptions"), ("success_criteria", "Success criteria")):
            if scope.get(key):
                body += [f"<h3>{title}</h3>", items(scope[key])]
    configured_sources = state["config"].get("sources") or scope.get("sources", [])
    if configured_sources:
        body.append("<details><summary>Sources recorded for the question</summary>")
        for index, source in enumerate(configured_sources, 1):
            body.append(source_note(source, index))
        body.append("</details>")
    body += ['</section><section aria-labelledby="finding"><h2 id="finding">Assessment at export</h2>']
    if check:
        body.append(check_html(check))
        if latest_recheck:
            body.append(f'<p><a href="#recheck-{latest_recheck}">Recorded independent recheck</a></p>')
        else:
            body.append(f'<p><a href="#attempt-{count}">Latest submitted attempt</a></p>')
    else:
        body.append("<p>No checker assessment has been committed.</p>")
    approach = e(pathway["mode"].capitalize())
    if pathway.get("attempt"):
        approach = f'<a href="#decision-{pathway["attempt"]}">{approach}</a>'
    body.append(f"<p>Research approach · {approach}</p>")
    if intake:
        validity = " · refresh due" if research_policy.intake_expired(intake) else ""
        body.append(
            f'<p><a href="#attempt-{intake["attempt"]}">Intake recorded '
            f'{e(intake["recorded_on"])}</a>{validity}</p>'
        )
    if pending_novelty:
        body.append(f"<p>Novelty review pending for the candidate<br>{e(pending_novelty)}</p>")
    body.append("</section>")

    if count:
        body.append('<section aria-labelledby="history"><h2 id="history">Attempt history</h2>')
        body.append("<p>Each entry preserves the assessment recorded at the time.</p>")
    assessed_sources = {}
    practice_decisions = learning.during(state) or bool(recap)
    for number, entry in enumerate(history, 1):
        response, original = entry["response"], entry["check"]
        body += [
            f'<article aria-labelledby="attempt-{number}"><h3 id="attempt-{number}" tabindex="-1">Attempt {number}</h3>',
            check_html(original),
        ]
        research = entry.get("research", {})
        assessment = research.get("assessment")
        if assessment:
            body.append(assessment_html(assessment, number))
            for index, source in enumerate(assessment["sources"], 1):
                assessed_sources[source["url"]] = (f"source-{number}-{index}", source)
        if change := research.get("pathway"):
            body.append(decision_html(change, number, history, assessed_sources, practice_decisions))

        body += [
            "<details><summary>Submitted strategy and candidate</summary><dl>",
            field("Strategy", response.get("strategy")),
            field("Candidate claim", response.get("claim")),
            field("Suggested next action", response.get("next_action")),
            "</dl>",
        ]
        for index, source in enumerate(response.get("sources", []), 1):
            body.append(source_note(source, index))
        body.append("</details>")

        if learning.during(state):
            body.append(lesson_html(
                state["objective"], original, response, "Learning milestone", entry.get("teaching")
            ))
        for index, recheck in rechecks.get(number, []):
            body.append(
                f'<aside aria-labelledby="recheck-{index}"><h3 id="recheck-{index}" tabindex="-1">'
                f'Independent recheck</h3>{check_html(recheck)}</aside>'
            )
        body.append("</article>")
    if count:
        body.append("</section>")
    if recap:
        body.append('<section aria-labelledby="recap"><h2 id="recap">Learning recap</h2>')
        body.append(lesson_html(
            state["objective"], check, history[-1]["response"], "Practice with the latest checkpoint"
        ))
        body.append("</section>")
    body.append("</main>")
    return (
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'">'
        f"<title>Research notebook</title><style>{STYLE}</style><body>{''.join(body)}</body></html>\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--output", type=Path, required=True, help="new local .html file")
    args = parser.parse_args()
    if args.output.suffix.lower() != ".html":
        parser.error("--output must end in .html")
    try:
        # The engine replaces this file atomically. Read one open snapshot.
        with (args.run / "state.json").open(encoding="utf-8") as snapshot:
            state = json.load(snapshot)
        page = render(state, xfactor.latest_check(state), datetime.now(timezone.utc))
        with NamedTemporaryFile(dir=args.output.parent, mode="w", encoding="utf-8") as output:
            output.write(page)
            output.flush()
            # Publish the complete file without replacing any existing destination.
            args.output.hardlink_to(output.name)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Notebook export failed: {error}\n")


if __name__ == "__main__":
    main()
