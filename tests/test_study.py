"""Exercise the same HTTP handler, HTML forms and run receipts used by the local study desk."""

import http.client
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import types
import unittest
import urllib.request
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from integrations import study
from integrations.study_lessons import DAY


class Form(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.values = {}
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "input" and a.get("type") == "hidden":
            self.values[a["name"]] = a["value"]


class Transport:
    """Pass real HTTP messages through BaseHTTPRequestHandler without opening a socket."""

    def __init__(self, desk):
        self.server = types.SimpleNamespace(desk=desk, prefix="/private/", server_port=4321)

    def exchange(self, path="", form=None, origin="http://127.0.0.1:4321"):
        stream = BytesIO()
        data = urlencode(form).encode() if form is not None else b""
        method = "GET" if form is None else "POST"
        raw = (
            f"{method} /private/{path} HTTP/1.0\r\nHost: 127.0.0.1:4321\r\nOrigin: {origin}\r\n"
            f"Content-Type: application/x-www-form-urlencoded\r\nContent-Length: {len(data)}\r\n\r\n"
        ).encode() + data

        class TestHandler(study.Handler):
            def setup(self):
                self.rfile, self.wfile = BytesIO(raw), stream

            def finish(self):
                pass

        TestHandler(None, None, self.server)
        socket = types.SimpleNamespace(makefile=lambda *args: BytesIO(stream.getvalue()))
        response = http.client.HTTPResponse(socket)
        response.begin()
        return response.status, response.headers, response.read().decode()


class Study(unittest.TestCase):
    def setUp(self):
        fixtures = ROOT / "tests/.runs"
        fixtures.mkdir(exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=fixtures, ignore_cleanup_errors=True)
        self.addCleanup(temp.cleanup)
        directory = Path(temp.name)
        self.run = directory / "run"
        self.plugin = directory / "plugin"
        shutil.copytree(ROOT / "examples/plug-in", self.plugin)
        config = self.plugin / "config.json"
        goal = self.plugin / "objective.txt"
        subprocess.run(
            [sys.executable, ROOT / "research", "--run", self.run, "--config", config, "--goal-file", goal],
            check=True,
            capture_output=True,
        )
        self.now = 1_800_000_000
        self.web = Transport(study.Desk(self.run, lambda: self.now))
        self.private = self.run / ".learner-practice"
        self.state = self.run / "state.json"
        self.claim = "The minimum total route cost from S to T is 7."

    def page(self, path):
        code, headers, html = self.web.exchange(path)
        self.assertEqual(code, 200, html)
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(headers["Referrer-Policy"], "same-origin")
        return html

    def submit(self, path, action, **fields):
        inputs = Form(self.page(path)).values
        inputs.update(fields)
        code, headers, body = self.web.exchange(action, inputs)
        self.assertEqual(code, 303, body)
        return headers["Location"]

    def test_live_checkpoint_follows_research_and_inputs_without_rechecking_on_each_poll(self):
        committed = self.state.read_bytes()
        waiting = json.loads(committed)
        waiting["history"] = []
        self.state.write_text(json.dumps(waiting))
        desk = self.page("")
        self.assertIn("Waiting for a checked finding", desk)
        first = self.page("checkpoint")
        self.assertIn(f'data-checkpoint="{first}"', desk)

        self.state.write_bytes(committed)
        self.assertNotEqual(first, self.page("checkpoint"))
        desk = self.page("")
        self.assertIn(self.claim, desk)
        checked = self.page("checkpoint")
        self.assertIn(f'data-checkpoint="{checked}"', desk)
        with patch.object(study.lessons, "catalog", side_effect=AssertionError("unexpected recheck")):
            self.assertEqual(self.page("checkpoint"), checked)
            network = self.plugin / "network.json"
            network.write_bytes(network.read_bytes() + b"\n")
            self.assertNotEqual(self.page("checkpoint"), checked)
        self.assertNotIn(self.claim, self.page(""))
        self.assertFalse(self.private.exists())

    def test_live_recovery_after_blocked_link_is_repaired(self):
        network = self.plugin / "network.json"
        external = self.plugin.parent / "external.json"
        network.rename(external)
        network.symlink_to(external)
        self.assertNotIn(self.claim, self.page(""))
        blocked = self.page("checkpoint")
        data = external.read_bytes()
        external.write_bytes(data + b"\n")
        self.assertEqual(self.page("checkpoint"), blocked)
        network.unlink()
        network.write_bytes(data)
        self.assertNotEqual(self.page("checkpoint"), blocked)
        self.assertIn(self.claim, self.page(""))

        # A legitimate in-project link observes changes to its target as well.
        internal = self.plugin / "original.json"
        network.rename(internal)
        network.symlink_to(internal.name)
        self.assertIn(self.claim, self.page(""))
        checked = self.page("checkpoint")
        internal.write_bytes(data + b"\n")
        self.assertNotEqual(self.page("checkpoint"), checked)
        self.assertNotIn(self.claim, self.page(""))

    def test_delayed_uncued_transfer_privacy_and_restart(self):
        committed = self.state.read_bytes()
        page = "study/2"
        self.assertIn(self.claim, self.page(""))
        self.assertIn("network.json", self.page("source/2"))
        self.assertFalse(self.private.exists())
        self.assertIn(self.claim, self.page(page))
        self.submit(page, "answer/2", answer="my private answer <script>")
        compared = self.page(page)
        self.assertIn("my private answer &lt;script&gt;", compared)
        self.submit(page, "reflect/2", rating="revisit")
        self.assertIn("Practice one step", self.page(page))
        self.assertIn("Change in potential along the submitted route", self.page(page))
        self.submit(page, "answer/2", answer="my corrected reasoning")
        self.submit(page, "reflect/2", rating="ready")
        self.assertIn("Scheduled recall", self.page(page))
        self.assertFalse(self.private.exists())
        self.assertIn("Teach it back", Transport(study.Desk(self.run)).exchange(page)[2])
        code, _, _ = self.web.exchange("save", {"consent": "yes"}, origin="http://foreign.test")
        self.assertEqual(code, 403)
        self.assertEqual(self.web.exchange("save", {"consent": "yes"})[0], 303)
        saved = self.private / "study/session.json"
        self.assertEqual(saved.stat().st_mode & 0o777, 0o600)
        self.assertEqual(saved.parent.stat().st_mode & 0o777, 0o700)
        self.web = Transport(study.Desk(self.run, lambda: self.now))
        self.now += DAY - 1
        self.assertIn("Scheduled recall", self.page(page))
        self.now += 1
        recall = self.page(page)
        self.assertIn("From memory", recall)
        for text in (self.claim, "inequalities", "my corrected reasoning", "Worked comparison"):
            self.assertNotIn(text, recall)
        self.assertNotIn(self.claim, self.page(""))
        self.submit(page, "answer/2", answer="A route attains the bound.")
        self.submit(page, "reflect/2", rating="ready")
        transfer = self.page(page)
        self.assertIn("fabrication shop", transfer)
        for text in (self.claim, "Compare the complete production plans", "takes 10", "inequalities"):
            self.assertNotIn(text, transfer)
        self.submit(page, "answer/2", number="12", answer="Cut then finish.")
        self.assertIn("differs from", self.page(page))
        self.submit(page, "reflect/2", rating="revisit")
        self.submit(page, "answer/2", number="10", answer="Compared all three plans and used the press.")
        self.submit(page, "reflect/2", rating="ready")
        self.assertIn("Practice complete", self.page(page))
        code, headers, exported = self.web.exchange("export", {"download": "yes"})
        self.assertEqual(code, 200)
        self.assertIn("attachment", headers["Content-Disposition"])
        rows = json.loads(exported)["responses"]
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[0]["answer"], "my private answer <script>")
        self.assertEqual(rows[-1]["numeric_match"], True)
        self.assertEqual(self.web.exchange("erase", {"confirm": "erase"})[0], 303)
        self.assertFalse(saved.exists())
        self.assertNotIn("my private answer", self.page("history"))
        self.assertEqual(self.state.read_bytes(), committed)

    def test_concurrent_launches_respect_existing_consent(self):
        second = Transport(study.Desk(self.run, lambda: self.now))
        fields = Form(second.exchange("study/2")[2]).values
        self.assertEqual(second.exchange("answer/2", dict(fields, answer="Other in-memory session"))[0], 303)
        self.submit("study/2", "answer/2", answer="First saved answer")
        self.assertEqual(self.web.exchange("save", {"consent": "yes"})[0], 303)
        self.assertIn("Other in-memory session", second.exchange("history")[2])
        self.assertNotIn("First saved answer", second.exchange("history")[2])
        self.assertEqual(second.exchange("save", {"consent": "yes"})[0], 409)
        self.assertEqual(second.exchange("erase", {"confirm": "erase"})[0], 303)
        self.assertIn("First saved answer", self.page("history"))
        self.assertNotIn("Other in-memory session", self.page("history"))
        resumed = Transport(study.Desk(self.run))
        self.assertIn("First saved answer", resumed.exchange("history")[2])
        self.assertEqual(self.web.exchange("erase", {"confirm": "erase"})[0], 303)
        self.assertNotIn("First saved answer", resumed.exchange("history")[2])

    def test_authored_transfer_and_newer_researcher_note(self):
        bench = self.plugin.with_name("meter")
        bench.mkdir()
        (bench / "samples.json").write_text("[15, 25]")
        text = """import json, sys
from pathlib import Path
packet = json.load(sys.stdin)
rows = json.loads(Path('samples.json').read_text())
mean = sum(rows) / len(rows)
if packet['response']['certificate']['average'] == mean:
    print(json.dumps({'status':'verified', 'verified_claim':f'The sample mean is {mean}.',
      'detail':'Sum the two recorded samples and divide by two.',
      'study_exercise': {'prerequisite': {'question':'How do you find the center of two equally weighted readings?',
        'figure': {'caption':'Sample volumes', 'unit':'mL', 'values':[['First',10],['Second',10]]},
        'hint':'Start by finding the sum.', 'worked_answer':'Divide their sum by the count.'},
       'transfer': {'question':'Two equal pours contain 1 and 1.5 grams of dye per liter. Find the mixed concentration.',
        'worked_answer':'The equal volumes put the concentration halfway between the two.',
        'numeric':{'label':'Concentration in grams per liter', 'answer':'1.25'}}}}))
else:
    print(json.dumps({'status':'unresolved','detail':'The average differs.'}))
"""
        (bench / "check.py").write_text(text)
        config = bench / "config.json"
        config.write_text(
            json.dumps(
                {
                    "verifier": [sys.executable, "check.py"],
                    "verifier_scope": "claim",
                    "evidence_files": ["samples.json", "check.py"],
                }
            )
        )
        run = bench / "run"

        def cmd(command, *args, payload=None):
            return subprocess.run(
                [sys.executable, ROOT / "xfactor.py", command, *args],
                text=True,
                input=json.dumps(payload) if payload else "",
                check=True,
                capture_output=True,
            )

        cmd("start", "Check the average of two temperature measurements.", "--config", config, "--run", run)

        def submit_candidate():
            request = cmd("next", run).stdout
            self.assertNotIn("equal pours", request)
            self.assertNotIn("study_exercise", request)
            cmd(
                "submit",
                run,
                "-",
                payload={
                    "request_id": json.loads(request)["request_id"],
                    "strategy": "Compute sum and count.",
                    "certificate": {"average": 20},
                    "claim": "Mean is 20.",
                },
            )

        submit_candidate()
        self.web = Transport(study.Desk(run, lambda: self.now))
        path = "study/1"
        self.submit(path, "answer/1", answer="I would add both values.")
        self.submit(path, "reflect/1", rating="revisit")
        self.assertIn("equally weighted readings", self.page(path))
        self.assertIn("Start by finding the sum", self.page(path))
        self.assertIn("Sample volumes (mL)", self.page(path))
        self.assertIn('max="10" value="10"', self.page(path))
        self.assertNotIn("Divide their sum by the count", self.page(path))
        self.submit(path, "answer/1", answer="Divide the sum by two.")
        self.submit(path, "reflect/1", rating="ready")
        self.now += DAY
        self.assertNotIn("Sample volumes", self.page(path))
        self.assertNotIn("equal pours", self.page(path))
        self.submit(path, "answer/1", answer="Two samples: sum divided by two.")
        self.submit(path, "reflect/1", rating="ready")
        transfer = self.page(path)
        self.assertIn("equal pours", transfer)
        self.assertNotIn("halfway", transfer)
        self.assertNotIn("1.25", transfer)
        self.submit(path, "answer/1", answer="The equal volumes give equal weights.", number="1.2500")
        self.assertIn("matches the expected value", self.page(path))
        self.assertIn("halfway", self.page(path))
        cmd("context", run, "Read the samples as degrees Celsius. Earlier notes used Fahrenheit.")
        self.assertEqual(self.web.exchange(path)[0], 409)
        self.assertIn("A researcher note arrived", self.page(""))
        self.assertNotIn("The sample mean is", self.page(""))
        submit_candidate()
        self.assertIn("The sample mean is", self.page("study/2"))
        self.assertEqual(self.web.exchange(path)[0], 409)

    def test_loopback_server(self):
        try:
            server = study.serve(self.run)
        except PermissionError as exc:
            self.skipTest(f"Local socket binding restricted: {exc}")
        with server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base = f"http://127.0.0.1:{server.server_port}{server.prefix}"
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                with opener.open(base + "study/2", timeout=5) as reply:
                    self.assertEqual(reply.status, 200)
                    html = reply.read().decode()
                    self.assertIn(self.claim, html)
                fields = dict(Form(html).values, answer="Both bounds agree.")
                request = urllib.request.Request(
                    base + "answer/2",
                    data=urlencode(fields).encode(),
                    headers={"Origin": f"http://127.0.0.1:{server.server_port}"},
                )
                with opener.open(request, timeout=5) as reply:
                    self.assertIn("Compare your reasoning", reply.read().decode())
            finally:
                server.shutdown()
                thread.join(5)

    def test_changed_primary_and_unaffected_supplementary_progress(self):
        copy = self.plugin.with_name("supplementary")
        shutil.copytree(self.plugin, copy)
        state = json.loads(self.state.read_text())
        response = state["history"][1]["response"]
        cert = {"request_id": response["request_id"], "certificate": response["certificate"]}
        payload = copy / "supplementary.json"
        payload.write_text(json.dumps(cert))
        subprocess.run(
            [
                sys.executable,
                ROOT / "xfactor.py",
                "check-claim",
                self.run,
                "--attempt",
                "2",
                "--config",
                copy / "config.json",
                "--certificate",
                payload,
            ],
            check=True,
            capture_output=True,
        )
        claim = next((self.run / "claim-checks").glob("*.json")).stem
        for key in ["2", claim]:
            self.submit("study/" + key, "answer/" + key, answer="the lower bound matches")
            self.submit("study/" + key, "reflect/" + key, rating="ready")
        old = Form(self.page("study/2")).values
        network = self.plugin / "network.json"
        edges = json.loads(network.read_text())
        edges[3][2] += 1
        network.write_text(json.dumps(edges))
        self.assertEqual(self.web.exchange("study/2")[0], 409)
        self.assertIn("Scheduled recall", self.page("study/" + claim))
        subprocess.run(
            [sys.executable, ROOT / "xfactor.py", "recheck", self.run], check=True, capture_output=True
        )
        self.assertIn("What changed", self.page("study/2"))
        self.assertIn("Teach it back", self.page("study/2"))
        self.assertIn("Scheduled recall", self.page("study/" + claim))
        self.assertIn("Historical", self.page("history"))
        self.assertEqual(self.web.exchange("answer/2", dict(old, answer="late answer"))[0], 409)


if __name__ == "__main__":
    unittest.main()
