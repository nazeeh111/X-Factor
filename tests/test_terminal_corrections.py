import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class TerminalCorrections(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.run = self.base / "run"
        self.cfg = self.base / "checker.json"
        (self.base / "reading").write_text("7")
        (self.base / "check.py").write_text(
            "import json,sys\nfrom pathlib import Path\n"
            "p=json.load(sys.stdin); n=int(Path('reading').read_text()); ok=p['response']['certificate']==n\n"
            "print(json.dumps(dict(status='verified' if ok else 'unresolved',detail='Reading checked',"
            "verified_claim='Recorded value '+str(n))))\n")
        self.cfg.write_text(json.dumps({"verifier": [sys.executable, "check.py"],
                             "evidence_files": ["reading", "check.py"], "verifier_scope": "objective"}))

    def cli(self, *args, payload=None, program="xfactor.py", text=False):
        result = subprocess.run([sys.executable, ROOT / program, *map(str, args)], check=True,
                                input=None if payload is None else json.dumps(payload), capture_output=True,
                                text=True, timeout=120).stdout
        return result if text else json.loads(result)

    def start(self, steps=4):
        self.cli("start", "Find the recorded value.", "--run", self.run, "--config", self.cfg, "--steps", steps)

    def submit(self, n):
        packet = self.cli("next", self.run)
        return self.cli("submit", self.run, "-", payload=dict(request_id=packet["request_id"], strategy="read",
                                                               claim=str(n), certificate=n))

    def test_concern_reopens_completed_assessment_and_bounds_inherited_checker(self):
        self.start()
        self.assertEqual(self.submit(7)["status"], "verified")
        original = json.loads((self.run / "state.json").read_text())["history"]
        note = "Check the corrected measurement offset before using this result."
        receipt = self.cli("context", self.run, "--attempt", "1", note)
        self.assertTrue(receipt["completion_reopened"])
        self.assertEqual(receipt["status"], "active")
        progress = self.cli("--progress", self.run, program="research")
        self.assertTrue(progress["latest_assessment"]["later_researcher_context"])
        self.assertEqual((progress["completed_rounds"], progress["round_limit"]), (1, 4))
        handoff = self.cli("report", self.run, "--handoff", text=True)
        self.assertNotIn("verified the original objective", handoff)
        self.assertNotIn(note, handoff)
        self.assertTrue(self.cli(self.run, program="integrations/manuscript.py")["primary"]["later_researcher_context"])
        self.assertEqual(self.submit(7)["verifier_scope"], "claim")
        self.assertEqual(self.cli("status", self.run)["status"], "active")
        self.assertEqual(json.loads((self.run / "state.json").read_text())["history"][:1], original)
        (self.base / "reading").write_text("8")
        self.cli("equip", self.run, "--config", self.cfg)
        self.assertEqual(self.submit(8)["status"], "verified")
        self.assertEqual(self.cli("--progress", self.run, program="research")["status"], "verified")

    def test_spent_or_cancelled_run_accepts_notice_without_spending_again(self):
        self.start(1)
        self.submit(7)
        self.assertEqual(self.cli("--resume", self.run, "--context-attempt", "1", "--context", "Reassess the instrument.",
                                  program="research")["status"], "exhausted")
        self.cli("--cancel", self.run, program="research")
        self.assertEqual(self.cli("context", self.run, "--attempt", "1", "Reassess its units.")["status"], "cancelled")
        self.assertEqual(self.cli("--resume", self.run, program="research")["status"], "cancelled")
        status = self.cli("--progress", self.run, program="research")
        self.assertTrue(status["latest_assessment"]["later_researcher_context"])
        self.assertEqual((status["completed_rounds"], status["round_limit"]), (1, 1))
