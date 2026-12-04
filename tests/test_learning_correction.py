"""Replay a saved certificate after its independent checker narrows the result."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECKER = '''
import json
from pathlib import Path
import sys

candidate = json.load(sys.stdin)["response"]["certificate"]
rows = json.loads(Path("rows.json").read_text())
full, prefix = sum(rows), sum(rows[:2])
if full == candidate["total"]:
    finding = {"status": "verified", "detail": f"All three rows sum to {full}.",
               "verified_claim": f"The full sum is {full}."}
elif prefix == candidate["prefix"]:
    finding = {"status": "partial", "detail": f"All rows sum to {full}; the first two sum to {prefix}.",
               "verified_claim": f"The first two rows sum to {prefix}."}
else:
    finding = {"status": "unresolved", "detail": "Neither the full sum nor the prefix matches."}
print(json.dumps(finding))
'''


class LearningCorrection(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.run = self.work / "run"
        self.state = self.run / "state.json"
        self.rows = self.work / "rows.json"
        self.rows.write_text("[2, 3, 4]")
        (self.work / "check.py").write_text(CHECKER)
        self.config = self.work / "config.json"
        self.config.write_text(json.dumps({"verifier": [sys.executable, "check.py"],
                                           "evidence_files": ["rows.json", "check.py"]}))

    def command(self, program, *args, payload=None, success=True):
        result = subprocess.run([sys.executable, ROOT / program, *args], text=True, capture_output=True,
                                input=json.dumps(payload) if payload is not None else "")
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result

    def start(self, schedule, *options):
        self.command("xfactor.py", "start", "--run", self.run, "--config", self.config,
                     "Certify the total of three sensor rows.", "--learning", schedule, *options)
        request = json.loads(self.command("xfactor.py", "next", self.run).stdout)
        verdict = self.command("xfactor.py", "submit", self.run, "-", payload={
            "request_id": request["request_id"], "certificate": {"total": 9, "prefix": 5},
            "strategy": "Sum the three entries.", "claim": "The full sum is 9.",
            "learning_note": {"intuition": "Keep treating the full sum as nine."},
        })
        self.assertEqual(json.loads(verdict.stdout)["status"], "verified")

    def practice(self, *args, payload=None, success=True):
        return self.command("integrations/passes.py", "practice", self.run, *args,
                            payload=payload, success=success)

    def notebook(self, name):
        page = self.work / (name + ".html")
        self.command("integrations/notebook.py", self.run, "--output", page)
        return page.read_text()

    def test_same_candidate_changes_from_verified_to_partial(self):
        self.start("both")
        draft = json.loads(self.practice("--start-local").stdout)
        self.practice("--exercise", "-", payload={"question_id": draft["question_id"],
                      "concept": "Bound the sum", "intuition": "Use each term once.",
                      "question": "Which sum is checked?", "rubric": "Include all terms."})
        secret = "private learner explanation 79234"
        self.practice("--answer", "-", payload={"question_id": draft["question_id"],
                      "response": secret, "uncertain": False})
        self.rows.write_text("[2, 3, 7]")
        recheck = self.command("xfactor.py", "recheck", self.run)
        self.assertEqual(json.loads(recheck.stdout)["status"], "partial")
        committed = self.state.read_bytes()
        saved = self.run / ".learner-practice" / "session.json"
        previous_session = saved.read_bytes()
        self.practice("--handoff", success=False)
        self.assertEqual(saved.read_bytes(), previous_session)

        with self.subTest(surface="scheduled lesson"):
            self.assertIn("Why the assessment changed", recheck.stderr)
            self.assertIn("#/history/0", recheck.stderr)
            self.assertIn("#/rechecks/0", recheck.stderr)
            self.assertNotIn("Keep treating the full sum as nine", recheck.stderr)
        with self.subTest(surface="self-paced lesson"):
            lesson = self.command("integrations/passes.py", "lesson", self.run, "--answers").stdout
            self.assertIn("Why the assessment changed", lesson)
            self.assertIn("All three rows sum to 9.", lesson)
            self.assertIn("All rows sum to 12", lesson)
            self.assertIn("The first two rows sum to 5.", lesson)
            self.assertIn("1 registered input changed", lesson)
            self.assertNotIn(secret, lesson)
        with self.subTest(surface="offline notebook"):
            page = self.notebook("correction")
            self.assertIn("Why the assessment changed", page)
            self.assertIn("Learning milestone · historical checkpoint", page)
            self.assertIn('href="#attempt-1"', page)
            self.assertIn('href="#recheck-1"', page)
            self.assertNotIn("Keep treating the full sum as nine", page)
            self.assertNotIn(secret, page)
        with self.subTest(surface="read-only native tutoring"):
            packet = json.loads(self.command("integrations/passes.py", "learn", self.run).stdout)
            self.assertEqual(packet["checkpoint_record"], "state.json#/rechecks/0")
            self.assertEqual(packet["correction"]["before"]["locator"], {"attempt": 1})
            self.assertEqual(packet["correction"]["after"]["locator"], {"attempt": 1, "recheck": 1})
            self.assertNotIn(secret, json.dumps(packet))
        self.assertEqual(self.state.read_bytes(), committed)
        self.practice("--forget")
        draft = json.loads(self.practice("--start-local").stdout)
        with self.subTest(surface="opt-in practice"):
            corrected = draft["evidence"]["correction"]
            self.assertEqual(corrected["before"]["finding"]["status"], "verified")
            self.assertEqual(corrected["after"]["finding"]["status"], "partial")
            self.assertNotIn(secret, json.dumps(draft))
        self.assertEqual(self.state.read_bytes(), committed)

    def test_recap_keeps_an_earlier_recheck_with_its_own_attempt(self):
        settings = json.loads(self.config.read_text())
        settings["verifier_scope"] = "claim"
        self.config.write_text(json.dumps(settings))
        self.start("both", "--steps", "3")

        def submit(total):
            request = json.loads(self.command("xfactor.py", "next", self.run).stdout)
            return self.command("xfactor.py", "submit", self.run, "-", payload={
                "request_id": request["request_id"], "certificate": {"total": total, "prefix": 5},
                "strategy": "Check the full sum and the two-row prefix.", "claim": f"The full sum is {total}."})

        submit(8)
        self.rows.write_text("[2, 3, 7]")
        self.command("xfactor.py", "recheck", self.run, "--attempt", "1")
        recap = submit(12).stderr.split("## Learning recap", 1)[1]
        self.assertIn("The full sum is 12.", recap.split("[Checkpoint record]", 1)[0])
        earlier = next(line for line in recap.splitlines() if line.startswith("- [Attempt 1]"))
        self.assertIn("#/rechecks/0", earlier)
        self.assertIn("The first two rows sum to 5.", earlier)
        self.assertNotIn("The full sum is 9.", recap)
        self.assertNotIn("Explain it yourself", recap)

        self.rows.write_text("[2, 4, 7]")
        replay = self.command("integrations/passes.py", "lesson", self.run).stdout
        earlier = next(line for line in replay.splitlines() if line.startswith("- [Attempt 1]"))
        self.assertIn("unresolved", earlier)
        self.assertNotIn("sum to 5", earlier)

    def test_results_only_and_live_drift(self):
        self.start("off")
        self.rows.write_text("[2, 3, 7]")
        recheck = self.command("xfactor.py", "recheck", self.run)
        self.assertEqual(recheck.stderr, "")
        page = self.notebook("results")
        self.assertIn("Independent recheck", page)
        self.assertNotIn("Why the assessment changed", page)
        self.assertNotIn("Explain it yourself", page)
        lesson = self.command("integrations/passes.py", "lesson", self.run).stdout
        with self.subTest(surface="explicit opt-in for results-only"):
            self.assertIn("Why the assessment changed", lesson)
            self.assertNotIn("All three rows sum to 9.", lesson)
        self.rows.write_text("[2, 4, 7]")
        packet = json.loads(self.command("integrations/passes.py", "learn", self.run).stdout)
        self.assertTrue(packet["finding"]["needs_recheck"])
        self.assertEqual(packet["checkpoint_record"], "state.json#/rechecks/0")
        self.assertNotIn("correction", packet)

    def test_worked_answer_explains_a_premise_change_at_constant_result(self):
        checker = self.work / "check.py"
        checker.write_text(CHECKER.replace("print(json.dumps(finding))",
            "finding['assumptions'] = [Path('premise.txt').read_text()]\nprint(json.dumps(finding))"))
        prior = "Old operating envelope"
        current = "Corrected operating envelope"
        premise = self.work / "premise.txt"
        premise.write_text(prior)
        config = json.loads(self.config.read_text())
        config["evidence_files"].append(premise.name)
        self.config.write_text(json.dumps(config))
        self.start("off")
        premise.write_text(current)
        rechecked = self.command("xfactor.py", "recheck", self.run)
        self.assertEqual(rechecked.stderr, "")
        state = self.state.read_bytes()
        hidden = self.command("integrations/passes.py", "lesson", self.run).stdout
        self.assertNotIn(prior, hidden)
        self.assertNotIn(current, hidden)
        lesson = self.command("integrations/passes.py", "lesson", self.run, "--answers").stdout
        worked = lesson.split("**Worked guidance**", 1)[1]
        self.assertIn(prior, worked)
        self.assertIn(current, worked)
        self.assertEqual(worked.count("The full sum is 9."), 1)
        self.assertEqual(self.state.read_bytes(), state)

    def test_revalidation_distinguishes_input_changes_from_verdict_changes(self):
        self.start("end")
        self.rows.write_text("[3, 2, 4]")
        self.command("xfactor.py", "recheck", self.run)
        repeated = self.command("xfactor.py", "recheck", self.run)
        self.assertIn("How the assessment was revalidated", repeated.stderr)
        self.assertNotIn("Why the assessment changed", repeated.stderr)
        page = self.notebook("revalidated")
        self.assertEqual(page.count("How the assessment was revalidated"), 1)
        self.assertNotIn("Learning milestone", page)
        packet = json.loads(self.command("integrations/passes.py", "learn", self.run).stdout)
        comparison = packet["correction"]
        self.assertEqual(comparison["before"]["locator"], {"attempt": 1})
        self.assertEqual(comparison["after"]["locator"], {"attempt": 1, "recheck": 2})
        self.assertEqual(comparison["changed_fields"], ["evidence_sha256"])

        self.command("xfactor.py", "equip", self.run, "--config", self.config)
        packet = json.loads(self.command("integrations/passes.py", "learn", self.run).stdout)
        self.assertEqual(packet["finding"]["status"], "unresolved")
        self.assertNotIn("correction", packet)
