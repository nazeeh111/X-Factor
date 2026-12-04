import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "integrations" / "notebook.py"


class Outline(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.ids = set()
        self.hrefs = []
        self.tags = []
        self.feed(page)

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        for key, value in attrs:
            if key == "id":
                self.ids.add(value)
            if key == "href":
                self.hrefs.append(value)


class NotebookTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.run = Path(temporary.name)
        self.path = self.run / "notebook.html"
        self.evidence = self.run / "proof.txt"
        self.evidence.write_text("check this", encoding="utf-8")
        digest = hashlib.sha256(self.evidence.read_bytes()).hexdigest()
        self.unsafe_url = "https://alice:password@example.org/work?token=secret"
        first = {"status": "unresolved", "detail": "The original test failed."}
        final = {
            "status": "verified", "detail": "The sample passed.",
            "verified_claim": "A sample meets the bound.",
            "evidence_sha256": {"proof.txt": digest},
        }
        self.state = {
            "objective": 'Check <img src=x onerror="evil">.',
            "config": {},
            "cwd": str(self.run),
            "steps": 2,
            "status": "verified",
            "learning": "both",
            "history": [
                {
                    "response": {"claim": "Proposed sample", "sources": ["file:///tmp/private.txt"]},
                    "check": first,
                    "research": {"assessment": {
                        "phase": "intake",
                        "recorded_on": "2020-01-01",
                        "scope": "Literature and exact statement",
                        "coverage": {"status": {"status": "limited", "detail": "One source"}},
                        "sources": [{"title": "Author notes", "url": self.unsafe_url}],
                    }},
                },
                {
                    "response": {"claim": "A sample meets the bound."},
                    "check": final,
                    "research": {"pathway": {
                        "mode": "moonshot", "previous": "focused",
                        "rationale": "The original method excluded a case.",
                        "next_test": "Check that case.", "evidence": [1, self.unsafe_url],
                    }},
                },
            ],
        }

    def write_state(self):
        path = self.run / "state.json"
        path.write_text(json.dumps(self.state), encoding="utf-8")
        return path

    def export(self, *options):
        return subprocess.run(
            [sys.executable, str(EXPORT), str(self.run), "--output", str(self.path), *options],
            capture_output=True, text=True, check=False,
        )

    def test_shareable_trace_is_read_only(self):
        state_path = self.write_state()
        original = state_path.read_bytes()
        result = self.export()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = self.path.read_text(encoding="utf-8")
        outline = Outline(page)
        self.assertIn("main", outline.tags)
        self.assertNotIn("img", outline.tags)
        self.assertNotIn("script", outline.tags)
        self.assertIn("&lt;img", page)
        self.assertIn("The original method excluded a case.", page)
        self.assertIn("Learning milestone", page)
        self.assertIn("Learning recap", page)
        self.assertIn("refresh due", page)
        self.assertIn("#attempt-1", outline.hrefs)
        self.assertIn("#source-1-1", outline.hrefs)
        self.assertTrue(all(link.startswith("#") and link[1:] in outline.ids for link in outline.hrefs))
        for private in (self.unsafe_url, "password", "token=secret", "file://", str(self.run)):
            self.assertNotIn(private, page)
        self.assertEqual(state_path.read_bytes(), original)
        self.assertEqual(self.evidence.read_text(encoding="utf-8"), "check this")

        self.path.write_text("an unrelated file", encoding="utf-8")
        self.assertEqual(self.export().returncode, 1)
        self.assertEqual(self.path.read_text(encoding="utf-8"), "an unrelated file")

    def test_stale_finding_and_disabled_learning(self):
        self.state["learning"] = "off"
        self.write_state()
        self.evidence.write_text("changed", encoding="utf-8")
        result = self.export()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = self.path.read_text(encoding="utf-8")
        current, history = page.split('<h2 id="history">', 1)
        self.assertIn("Needs recheck", current)
        self.assertNotIn("A sample meets the bound", current)
        self.assertIn("A sample meets the bound", history)
        self.assertNotIn("Learning milestone", page)
        self.assertNotIn("Learning recap", page)
        self.assertNotIn("Compare with the recorded research decision", page)

    def test_decision_practice_uses_only_cited_historical_evidence(self):
        self.state["history"][0]["research"]["assessment"]["sources"][0]["observation"] = (
            "The prior argument assumed equal lengths."
        )
        self.state["history"][0]["research"]["assessment"]["sources"].append(
            {"title": "Other source", "url": "https://example.org/other",
             "observation": "Unrelated observation."}
        )
        self.write_state()
        self.evidence.write_text("changed", encoding="utf-8")
        result = self.export()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = self.path.read_text(encoding="utf-8")
        exercise = page.split('id="decision-2"', 1)[1].split("</details>", 1)[0]
        prompt, answer = exercise.split("<details>", 1)
        self.assertIn('href="#attempt-1"', prompt)
        self.assertIn("Checker at that attempt · unresolved. The original test failed.", prompt)
        self.assertIn('href="#source-1-1"', prompt)
        self.assertIn("Model-reported source observation · The prior argument assumed equal lengths.", prompt)
        self.assertIn("Which assumption or method would you change", prompt)
        self.assertNotIn("Unrelated observation.", prompt)
        self.assertNotIn("A sample meets the bound.", exercise)
        self.assertNotIn(self.unsafe_url, page)
        self.assertNotIn("The original method excluded a case.", prompt)
        self.assertIn("The original method excluded a case.", answer)
        self.assertIn("Check that case.", answer)
        self.assertIn("Needs recheck", page)

    def test_committed_snapshot_can_exceed_protocol_message_limit(self):
        self.state["history"][0]["response"]["certificate"] = "x" * (1024 * 1024)
        self.assertGreater(self.write_state().stat().st_size, 1024 * 1024)
        result = self.export("--include-certificate", "1")
        self.assertEqual(result.returncode, 0, result.stderr)
        page = self.path.read_text(encoding="utf-8")
        self.assertIn("A sample meets the bound", page)
        self.assertIn("exceeds the 2 KiB inline limit", page)
        self.assertIn("status RUN --attempt 1", page)
        self.assertNotIn("x" * 100, page)

    def test_explicit_certificate_is_escaped_and_stays_with_its_attempt(self):
        self.state["learning"] = "off"
        first, second = self.state["history"]
        first["response"]["certificate"] = {"unpublished": "withheld-witness"}
        second["response"]["certificate"] = {"route": ["S", "T"], "comment": "<iframe>reviewed</iframe>"}
        self.write_state()
        self.assertEqual(self.export().returncode, 0)
        default = self.path.read_text()
        self.assertIn("status RUN --attempt 1", default)
        self.assertIn("status RUN --attempt 2", default)
        self.assertNotIn("withheld-witness", default)
        self.assertNotIn("reviewed", default)

        self.path = self.run / "selected.html"
        result = self.export("--include-certificate", "2")
        self.assertEqual(result.returncode, 0, result.stderr)
        page = self.path.read_text()
        before, selected = page.split('<h3 id="attempt-2"', 1)
        self.assertNotIn("Submitted certificate (JSON)", before)
        self.assertIn("Submitted certificate (JSON)", selected)
        self.assertIn("&lt;iframe&gt;reviewed&lt;/iframe&gt;", selected)
        self.assertNotIn("iframe", Outline(page).tags)
        self.assertNotIn("withheld-witness", page)
        self.assertNotIn(str(self.run), page)
        self.path = self.run / "absent.html"
        self.assertNotEqual(self.export("--include-certificate", "3").returncode, 0)
        self.assertFalse(self.path.exists())

    def test_public_source_links_preserve_offline_page_and_locator_privacy(self):
        safe = "https://research.example.org/papers/a"
        hidden = ["https://user:private@research.example.org/ref", "file:///tmp/hidden",
                  "javascript:void(0)", "http://127.0.0.1/hidden", "http://host.local/hidden",
                  "http://foo.example.org\\@host.local/hidden", "http://0x7f.1/hidden"]
        self.state["config"]["sources"] = [{"title": "Study", "url": safe + "?token=secret#section"}]
        self.state["config"]["sources"] += [{"title": "Record", "url": url} for url in hidden]
        self.write_state()
        result = self.export()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = self.path.read_text()
        outline = Outline(page)
        self.assertEqual([href for href in outline.hrefs if not href.startswith("#")], [safe])
        self.assertIn('rel="noreferrer"', page)
        self.assertIn("query or fragment omitted", page)
        self.assertIn("default-src 'none'", page)
        for value in [*hidden, "token=secret", "#section"]:
            self.assertNotIn(value, page)

    def test_recheck_supersedes_latest_original_assessment(self):
        final = self.state["history"][-1]["check"]
        self.state["history"][-1]["check"] = {"status": "conditional", "detail": "Initial assessment."}
        self.state["rechecks"] = [{"attempt": 2, "revision": 0, "check": final}]
        self.write_state()
        result = self.export()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = self.path.read_text(encoding="utf-8")
        self.assertIn('href="#recheck-1"', page)
        self.assertIn('id="recheck-1"', page)
        self.assertIn("Initial assessment", page)


if __name__ == "__main__":
    unittest.main()
