"""Research packets keep a corrected assessment and the user's current lesson preference."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RevisionContext(unittest.TestCase):
    def test_resume_switches_teaching_without_spending_or_replacing_research_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = root / "config.json"
            cfg.write_text("{}")
            run = root / "run"

            def call(*args):
                raw = subprocess.check_output([sys.executable, str(ROOT / "research"), *map(str, args)],
                                              stderr=subprocess.DEVNULL)
                return json.loads(raw)

            original = call("Research this question", "--run", run, "--config", cfg, "--learning", "both")
            off = call("--resume", run, "--learning", "off")
            self.assertIn("learning", original)
            self.assertEqual(off, {k: v for k, v in original.items() if k != "learning"})
            self.assertNotIn("learning", json.loads((run / "state.json").read_text())["pending"])
            self.assertEqual(call("--resume", run, "--learning", "both"), original)

    def test_model_receives_previous_and_effective_finding_after_a_correction(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            goal = "Count the accepted samples."
            run, cfg, data = root / "run", root / "config.json", root / "samples.json"
            checker = root / "check.py"
            checker.write_text(
                "import json, pathlib, sys\n"
                "request=json.load(sys.stdin)\n"
                "count=sum(json.loads(pathlib.Path('samples.json').read_text()))\n"
                "print(json.dumps(dict(status='partial',detail='Observed samples.',verified_claim=f'Count is {count}.')))\n"
            )
            cfg.write_text(json.dumps(dict(verifier=[sys.executable, checker.name],
                                           evidence_files=[checker.name, data.name])))
            data.write_text("[1,1]")

            def cli(*args, payload=None):
                r = subprocess.run([sys.executable, str(ROOT / "xfactor.py"), *map(str, args)],
                                   input=json.dumps(payload) if payload else None, text=True,
                                   capture_output=True, check=True)
                return json.loads(r.stdout)

            cli("start", goal, "--run", run, "--config", cfg)
            packet = cli("next", run)
            cli("submit", run, "-", payload=dict(request_id=packet["request_id"], strategy="Count samples",
                                                  claim="Observed count", certificate={"set": "observed"}))
            data.write_text("[1,0]")
            stale = cli("status", run)["latest"]
            self.assertEqual(stale["changed_inputs"], [data.name])
            self.assertTrue(stale["needs_recheck"])
            cli("recheck", run)
            cli("recheck", run)
            p = cli("next", run)
            recent, = p["previous"]
            self.assertEqual(recent["check"]["verified_claim"], "Count is 1.")
            correction = recent["revised_from"]
            self.assertEqual(correction["historical_check"]["verified_claim"], "Count is 2.")
            self.assertEqual(correction["historical_record"], {"attempt": 1})
            self.assertEqual(correction["current_record"], {"attempt": 1, "recheck": 2})
            self.assertEqual(set(correction["changed_fields"]), {"verified_claim", "evidence_sha256"})
            self.assertEqual(p["objective"], goal)
            data.write_text("[0,0]")
            refreshed = cli("next", run)
            self.assertNotEqual(refreshed["request_id"], p["request_id"])
            self.assertNotIn("revised_from", refreshed["previous"][0])
            self.assertTrue(refreshed["previous"][0]["check"]["needs_recheck"])
