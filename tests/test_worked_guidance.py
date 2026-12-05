import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from integrations import learning


ROOT = Path(__file__).resolve().parents[1]


class WorkedGuidanceTests(unittest.TestCase):
    def test_route_reveal_uses_recorded_calculation(self):
        example = ROOT / "examples/plug-in"
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp) / "run"
            subprocess.run(
                [ROOT / "research", "--config", example / "config.json", "--goal-file",
                 example / "objective.txt", "--run", run, "--learning", "both"],
                check=True, capture_output=True,
            )
            state = run / "state.json"
            original = state.read_bytes()
            worked = json.loads(original)["history"][1]["check"]["worked_example"]
            self.assertIn("2 + 1 + 4 = 7", worked)
            lesson = [sys.executable, ROOT / "integrations/passes.py", "lesson", run]
            question = subprocess.check_output(lesson, text=True)
            answer = subprocess.check_output([*lesson, "--answers"], text=True)
            self.assertNotIn(worked, question)
            self.assertIn(worked, answer)
            self.assertIn(state.resolve().as_uri() + "#/history/1/check/worked_example", answer)
            notebook = Path(tmp) / "notebook.html"
            subprocess.run([sys.executable, ROOT / "integrations/notebook.py", run,
                            "--output", notebook], check=True, capture_output=True)
            self.assertIn("<summary>Reveal worked guidance</summary><p>" + worked, notebook.read_text())
            self.assertEqual(original, state.read_bytes())
            subprocess.run([sys.executable, ROOT / "xfactor.py", "recheck", run],
                           check=True, capture_output=True)
            replay = subprocess.check_output([*lesson, "--answers"], text=True)
            self.assertIn(state.resolve().as_uri() + "#/rechecks/0/check/worked_example", replay)

    def test_checker_text_remains_optional_and_scoped(self):
        candidate = {"certificate": {"annotation": "trial B", "reading": 12}}
        reported = "Subtracting the recorded zero offset of 2 from the reading of 12 gives 10."
        check = dict(status="conditional", detail="Subject to the recorded zero offset.",
                     worked_example=reported)
        self.assertEqual(learning.exercise("Calibrate this reading.", check, candidate)[3], reported)
        for status in ("unresolved", "rejected"):
            with self.subTest(status=status):
                self.assertNotIn(reported, learning.exercise("Calibrate.", dict(check, status=status), candidate))
        for missing in (None, "", {"unexpected": "shape"}):
            with self.subTest(worked_example=missing):
                saved = dict(check, worked_example=missing)
                answer = learning.exercise("Calibrate.", saved, candidate)[3]
                self.assertIn("The altered certificate would need its own assessment.", answer)
                self.assertNotIn("finding used", answer)
