"""Replay answer-dependent practice and navigate its evidence through the public HTTP interface."""

import json
import subprocess
import sys
import unittest
from html.parser import HTMLParser
from urllib.parse import urldefrag

import test_study as desk


class EvidenceLink(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.url = None
        self.feed(page)

    def handle_starttag(self, tag, attrs):
        url = dict(attrs).get("href", "")
        if tag == "a" and "field=" in url:
            self.url = urldefrag(url).url


class RelatedPractice(unittest.TestCase):
    setUp = desk.Study.setUp
    page = desk.Study.page
    submit = desk.Study.submit

    def enter_transfer(self, number):
        self.web = desk.Transport(desk.study.Desk(self.run, lambda: self.now))
        self.path = "study/" + number
        self.answer = "answer/" + number
        self.reflect = "reflect/" + number
        for response in ("I can explain the finding.", "I remember the checked steps."):
            self.submit(self.path, self.answer, answer=response)
            self.submit(self.path, self.reflect, rating="ready")
            self.now += desk.DAY
        return self.page(self.path)

    def submit_value(self, number):
        self.submit(self.path, self.answer, answer="A private learner's calculation.", number=number)
        return self.page(self.path)

    def assert_related(self, entered, pointer, value, new_answer, original_answer):
        original = self.page(self.path)
        worked = self.submit_value(entered)
        self.assertIn('value="followup"', worked)
        evidence = EvidenceLink(worked).url
        self.assertIsNotNone(evidence)
        focused = self.page(evidence)
        self.assertIn(f'<code>{pointer}</code><pre>{value}</pre>', focused)
        self.submit(self.path, self.reflect, rating="followup")
        related = self.page(self.path)
        self.assertNotEqual(original, related)
        self.assertNotIn("Worked comparison", related)
        self.assertNotIn("Certificate field", related)
        self.assertNotIn("A private learner", related)
        self.assertIn("differs from the expected", self.submit_value(original_answer))
        self.submit(self.path, self.reflect, rating="revisit")
        self.assertIn("matches the expected", self.submit_value(new_answer))
        self.submit(self.path, self.reflect, rating="ready")
        self.assertIn("Try a new problem", self.page(self.path))
        self.assertIn("matches the expected", self.submit_value(original_answer))
        self.submit(self.path, self.reflect, rating="ready")
        self.assertIn("Practice complete", self.page(self.path))
        return evidence

    def test_route_cut_and_finish(self):
        original = self.state.read_bytes()
        self.enter_transfer("2")
        self.assert_related("12.00", "/labels/T", "7", "14", "10")
        self.assertEqual(original, self.state.read_bytes())
        self.assertFalse(self.private.exists())

    def test_route_direct_finish(self):
        self.enter_transfer("2")
        self.assert_related("14", "/route/1", "&quot;A&quot;", "9", "10")

    def test_unmapped_and_correct_route(self):
        for number in ("13", "10"):
            with self.subTest(number=number):
                self.enter_transfer("2")
                worked = self.submit_value(number)
                self.assertNotIn('value="followup"', worked)
                fields = dict(desk.Form(worked).values, rating="followup")
                self.assertEqual(self.web.exchange(self.reflect, fields)[0], 409)

    def test_private_resume_and_leave_followup(self):
        self.enter_transfer("2")
        for answer_before_leaving in (False, True):
            self.submit_value("12")
            self.submit(self.path, self.reflect, rating="followup")
            self.assertEqual(self.web.exchange("save", {"consent": "yes"})[0], 303)
            self.web = desk.Transport(desk.study.Desk(self.run, lambda: self.now))
            self.assertIn("loading dock", self.page(self.path))
            if answer_before_leaving:
                self.submit_value("18")
                self.web = desk.Transport(desk.study.Desk(self.run, lambda: self.now))
                self.assertIn("differs from", self.page(self.path))
            self.submit(self.path, self.reflect, rating="retry_transfer")
            self.assertIn("fabrication shop", self.page(self.path))
        self.assertEqual(self.web.exchange("erase", {"confirm": "erase"})[0], 303)
        self.assertIn("Teach it back", self.page(self.path))

    def test_cost_to_return_to_completion(self):
        # Count successful submitted forms after the first incorrect response.
        counts = {}
        for choice in ("revisit", "followup"):
            self.enter_transfer("2")
            worked = self.submit_value("12")
            if f'value="{choice}"' not in worked:
                continue
            actions = [(self.reflect, {"rating": choice})]
            if choice == "followup":
                actions.extend([(self.answer, {"number": "14", "answer": "3 + 11 beats 18."}),
                                (self.reflect, {"rating": "ready"})])
            actions.extend([(self.answer, {"number": "10", "answer": "Compare all three plans."}),
                            (self.reflect, {"rating": "ready"})])
            for action, fields in actions:
                self.submit(self.path, action, **fields)
            self.assertIn("Practice complete", self.page(self.path))
            counts[choice] = len(actions)
        self.assertEqual(counts["revisit"], 3)
        if "followup" in counts:
            self.assertEqual(counts["followup"], 5)

    def checked_mean(self):
        # Independent checker: the nested field is validated against registered measurements.
        bench = self.plugin.with_name("mean")
        bench.mkdir()
        self.run = bench / "run"
        readings = {"g/L~sample": [3, 7]}
        (bench / "measurements.json").write_text(json.dumps(readings))
        question = "Blend equal volumes at 1 and 1.5 g/L. What is the concentration?"
        branch = {
            "when": "2.5", "certificate_pointer": "/readings/g~1L~0sample/1",
            "observation": "2.5 is the sum of the concentrations in the two pours.",
            "question": "Two equal vials contain 4 and 8 mg/L. What concentration does mixing them give?",
            "worked_answer": "Divide 4 + 8 by two equal portions to get 6 mg/L.",
            "numeric": {"label": "Concentration in mg/L", "answer": "6"},
        }
        transfer = {
            "question": question, "worked_answer": "The midpoint is 1.25 g/L.",
            "numeric": {"label": "Concentration in g/L", "answer": "1.25"},
            "followups": [branch, dict(branch, when="0.5"), dict(branch, when=".500"),
                          dict(branch, when="0.25", certificate_pointer="/absent"),
                          dict(branch, when="1.25"), dict(branch, when="3", question=question),
                          dict(branch, when="4", numeric={"label": "result", "answer": "1.250"})],
        }
        (bench / "exercise.json").write_text(json.dumps(transfer))
        (bench / "check.py").write_text("""import json, sys
from pathlib import Path
cert = json.load(sys.stdin)["response"]["certificate"]
readings = json.loads(Path("measurements.json").read_text())
values = readings["g/L~sample"]
valid = cert["readings"] == readings and cert["mean"] == sum(values) / len(values)
if valid:
    print(json.dumps({"status": "verified", "detail": "The sample mean is 5 g/L.",
                      "study_exercise": {"transfer": json.loads(Path("exercise.json").read_text())}}))
else:
    print(json.dumps({"status": "unresolved", "detail": "The measurements or mean differ."}))
""")
        cfg = {"verifier": [sys.executable, "check.py"], "verifier_scope": "claim",
               "evidence_files": ["measurements.json", "exercise.json", "check.py"]}
        (bench / "config.json").write_text(json.dumps(cfg))

        def run(command, *args, data=None):
            return subprocess.run([sys.executable, desk.ROOT / "xfactor.py", command, *args],
                                  input=data, text=True, capture_output=True, check=True).stdout

        run("start", "Check the mean concentration.", "--config", bench / "config.json", "--run", self.run)
        request = json.loads(run("next", self.run))
        run("submit", self.run, "-", data=json.dumps({"request_id": request["request_id"],
            "strategy": "Compare the readings, sum and divide.", "certificate": {"readings": readings, "mean": 5},
            "claim": "The mean is 5 g/L."}))
        return bench

    def test_authored_mean_and_evidence_drift(self):
        bench = self.checked_mean()
        self.enter_transfer("1")
        url = self.assert_related("2.50", "/readings/g~1L~0sample/1", "7", "6", "1.25")
        with (bench / "exercise.json").open("a") as file:
            file.write("\n")
        self.assertEqual(self.web.exchange(url)[0], 409)
        subprocess.run([sys.executable, desk.ROOT / "xfactor.py", "recheck", self.run],
                       check=True, capture_output=True)
        self.assertEqual(self.web.exchange(url)[0], 409)
        self.assertIn("Historical", self.page("history"))
        self.assertIn("Teach it back", self.page(self.path))

    def test_authored_controls(self):
        self.checked_mean()
        for number in ("0.5", "0.25", "1.25", "3", "4", "17"):
            with self.subTest(number=number):
                self.enter_transfer("1")
                worked = self.submit_value(number)
                self.assertNotIn('value="followup"', worked)
                self.assertIsNone(EvidenceLink(worked).url)


if __name__ == "__main__":
    unittest.main()
