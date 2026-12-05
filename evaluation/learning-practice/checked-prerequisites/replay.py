"""Compare direct citations and a teaching prerequisite on the same checked flow problem."""

import copy
import json
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from integrations import study
from integrations import study_lessons as lessons
from integrations import study_views as views


def run(command, *args, data=None):
    result = subprocess.run([sys.executable, ROOT / "xfactor.py", command, *args], check=True,
                            input=json.dumps(data) if data else None, capture_output=True, text=True)
    return json.loads(result.stdout)


def fixture(work):
    checkout = work / "run"
    shutil.copy(Path(__file__).with_name("pipe_checker.py"), work)
    (work / "network.json").write_text("[3,5]")
    cfg = {"verifier": [sys.executable, "pipe_checker.py"], "verifier_scope": "claim",
           "evidence_files": ["pipe_checker.py", "network.json"]}
    (work / "config.json").write_text(json.dumps(cfg))
    run("start", "Certify the maximum integer outlet flow through the two junctions.",
        "--config", work / "config.json", "--run", checkout)
    for cert in ({"kind": "identity", "identity": "outlet = inlet"}, {"kind": "rating", "rating": 5}):
        pending = run("next", checkout)
        run("submit", checkout, "-", data={"request_id": pending["request_id"], "certificate": cert,
                                           "strategy": "Check this component of the bound.", "claim": cert["kind"]})
    parent = lessons.catalog(checkout)[1]["1"]
    citation = {key: parent[key] for key in ("key", "version", "scope")}
    citation.update(field="/identity", identity=parent["certificate"]["identity"],
                    domain=parent["finding"]["evidence_sha256"]["network.json"])
    (work / "premise.json").write_text(json.dumps(citation))
    cfg["evidence_files"].append("premise.json")
    (work / "child.json").write_text(json.dumps(cfg))
    witness = {"request_id": pending["request_id"],
               "certificate": {"kind": "optimum", "inlet_capacity": 3, "flow": [3, 1, 2, 3]}}
    (work / "witness.json").write_text(json.dumps(witness))
    run("check-claim", checkout, "--attempt", "2", "--config", work / "child.json",
        "--certificate", work / "witness.json")
    cards = lessons.catalog(checkout)[1]
    child, = set(cards) - {"1", "2"}
    assert cards[child]["claim"] == "The maximum outlet flow is 3."
    return checkout, cards, child


def target(cards, child, ref):
    parent = cards.get(ref.get("key"))
    if not parent or parent["version"] != ref.get("version") or parent["scope"] != ref.get("scope"):
        return None
    basis = cards[child]["finding"]["evidence_sha256"]["network.json"]
    if parent["finding"]["evidence_sha256"]["network.json"] != basis or basis != ref.get("domain"):
        return None
    try:
        identity = lessons.certificate_value(parent, ref.get("field"))
    except ValueError:
        return None
    return parent if identity == ref.get("identity") else None


def edges(cards):
    """Prototype one declared prerequisite per claim, omitting cycles and their dependents."""
    links = {}
    for key, card in cards.items():
        edge = card["finding"].get("study_exercise", {}).get("checked_prerequisite", {})
        if not isinstance(edge, dict) or not isinstance(edge.get("purpose"), str) or not edge["purpose"].strip():
            continue
        ref = edge.get("source")
        if isinstance(ref, dict) and target(cards, key, ref):
            links[key] = ref["key"]
    valid = {}
    for key, parent in links.items():
        cursor, seen = key, set()
        while cursor in links and cursor not in seen:
            seen.add(cursor)
            cursor = links[cursor]
        if cursor not in seen:
            valid[key] = parent
    return valid


class VisibleLinks(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.hrefs = []
        self.text = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.hrefs.append(dict(attrs)["href"])

    def handle_data(self, data):
        self.text.append(data)


def sources_view(cards, child, variant, catalog=False):
    """Two experimental layouts using the same evidence and X Factor's own record pages."""
    sections = []
    verified = edges(cards) if variant == "path" else {}
    for key in cards if catalog else [child]:
        card = cards[key]
        detail = card["finding"]["detail"]
        materials = card["finding"].get("study_exercise", {})
        addition = ""
        if variant == "path" and key in verified:
            edge = materials["checked_prerequisite"]
            ref = edge["source"]
            addition = "<p>Prerequisite: " + views.h(edge["purpose"]) + "</p>"
        elif variant == "citation" and "citation" in materials and target(cards, key, materials["citation"]):
            ref = materials["citation"]
        else:
            ref = None
        if ref:
            query = urlencode({"field": ref["field"], "version": ref["version"]})
            addition += views.link("source/" + ref["key"] + "?" + query, cards[ref["key"]]["claim"])
        sections.append("<section><h2>" + views.h(card["claim"]) + "</h2><p>" + views.h(detail) +
                        "</p>" + views.link("source/" + key, "Inspect this record") + addition + "</section>")
    return VisibleLinks("".join(sections))


def trial(work):
    checkout, cards, child = fixture(work)
    desk = study.Desk(checkout)
    purpose = cards[child]["finding"]["study_exercise"]["checked_prerequisite"]["purpose"]
    for variant in ("citation", "path"):
        for start in ("catalog", "finding"):
            visible = sources_view(cards, child, variant, catalog=start == "catalog")
            assert any(purpose in piece for piece in visible.text)
            choice, = [href for href in visible.hrefs if "?field=" in href]
            kind, (_, html, _) = desk.request(choice)
            assert kind == "page" and '<code>/identity</code><pre>&quot;outlet = inlet&quot;</pre>' in html
            assert cards["1"]["record"] in html and cards["2"]["claim"] not in html
            print(f"{variant:8s} {start:7s}  1 source navigation  correct identity, checkpoint and purpose")

    assert edges(cards) == {child: "1"}
    for defect in ("unknown", "stale", "scope", "domain", "cycle", "no declaration"):
        cases = copy.deepcopy(cards)
        edge = cases[child]["finding"]["study_exercise"]["checked_prerequisite"]
        if defect == "cycle":
            cases["1"]["finding"]["study_exercise"] = {"checked_prerequisite": {
                "source": {"key": child, "version": cases[child]["version"], "scope": cases[child]["scope"],
                           "field": "/flow/0", "identity": 3,
                           "domain": cases[child]["finding"]["evidence_sha256"]["network.json"]},
                "purpose": "Synthetic reverse edge."}}
        elif defect == "domain":
            cases["1"]["finding"]["evidence_sha256"]["network.json"] = "other network"
        elif defect == "no declaration":
            del cases[child]["finding"]["study_exercise"]["checked_prerequisite"]
        else:
            field = {"unknown": "key", "stale": "version", "scope": "scope"}[defect]
            edge["source"][field] = "different"
        assert not edges(cases), defect
    print("6/6 invalid or absent declarations suppressed; the outlet-rating decoy acquired no edge.")
    (work / "premise.json").write_text("{}")
    current = lessons.catalog(checkout)[1]
    assert child not in current and {"1", "2"} <= current.keys()
    invalid = subprocess.run([sys.executable, "pipe_checker.py"], cwd=work, input=json.dumps({
        "response": {"certificate": cards[child]["certificate"]}}), text=True, capture_output=True, check=True)
    assert json.loads(invalid.stdout)["status"] == "unresolved"
    print("Changing the registered conservation receipt withdraws the dependent optimum only.")


if __name__ == "__main__":
    fixtures = ROOT / "tests/.runs"
    fixtures.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=fixtures, ignore_cleanup_errors=True) as temp:
        trial(Path(temp))
