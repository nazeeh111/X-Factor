import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from integrations import learning
import xfactor


ROOT = Path(__file__).resolve().parents[1]


class WorkedGuidanceTests(unittest.TestCase):
    def test_off_reuses_scientific_checks_through_pending_and_recheck(self):
        example = ROOT / "examples/plug-in"

        def cli(*args, payload=None):
            output = subprocess.check_output(
                [sys.executable, ROOT / "xfactor.py", *args],
                input=json.dumps(payload) if payload is not None else None, text=True,
            )
            return json.loads(output)

        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp).resolve()
            for name in ("objective.txt", "network.json", "check.py"):
                shutil.copyfile(example / name, folder / name)
            config = dict(verifier=[sys.executable, "check.py"], evidence_files=["check.py", "network.json"])
            settings = folder / "config.json"
            settings.write_text(json.dumps(config))
            start = ["--goal-file", folder / "objective.txt", "--config", settings, "--learning", "off"]
            peer, run = folder / "peer", folder / "run"
            cli("start", "--run", peer, *start)
            packet = cli("next", peer)
            cases = json.loads((example / "controls.json").read_text())["cases"]
            reply = dict(strategy="Sum costs and label inequalities.", claim="Cost seven.",
                         certificate=cases[0]["certificate"], request_id=packet["request_id"])
            self.assertIn("worked_example", cli("submit", peer, "-", payload=reply))
            settings.write_text(json.dumps(dict(config, reuse_verified=True, verifier_scope="claim")))
            cli("start", "--run", run, "--steps", "4", *start)
            first = cli("next", run)
            self.assertIn("prior_recheck", first)
            self.assertTrue(first["related"])
            self.assertNotIn('"worked_example"', json.dumps(first))

            path = run / "state.json"
            state = json.loads(path.read_text())
            worked = state["history"][0]["check"]["worked_example"]
            # An older version persisted the unfiltered projections in its pending packet.
            pending = state["pending"]
            pending["previous"][0]["check"]["worked_example"] = worked
            pending["prior_recheck"]["check"]["worked_example"] = worked
            path.write_text(json.dumps(state))
            self.assertEqual(cli("next", run), first)
            reply.update(request_id=first["request_id"], certificate=cases[1]["certificate"])
            (run / "response.json").write_text(json.dumps(reply))
            self.assertEqual(cli("next", run), first)
            current = cli("submit", run, "-", payload=reply)
            self.assertNotEqual(worked, current["worked_example"])
            self.assertEqual(cli("recheck", run)["worked_example"], current["worked_example"])
            after = cli("next", run)
            self.assertEqual(after["reframe"]["attempts"], [1, 2])
            self.assertNotIn('"worked_example"', json.dumps(after))
            self.assertEqual(cli("status", run, "--attempt", "2")["effective_check"], current)

    def test_different_teaching_text_does_not_change_scientific_fields(self):
        for claim in ({}, {"verified_claim": "Calibration holds for this sample."}):
            check = dict(status="partial", detail="Sample fitted.", assumptions=["dry"], **claim)
            old, new = dict(check, worked_example="First method."), dict(check, worked_example="Second method.")
            self.assertEqual(xfactor.scientific_fields(old), xfactor.scientific_fields(new))
            self.assertTrue(xfactor.unchanged_finding(old, new))
            self.assertFalse(xfactor.unchanged_finding(old, dict(new, assumptions=["wet"])))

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
