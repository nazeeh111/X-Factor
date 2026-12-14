import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ENGINE = Path(__file__).resolve().parents[1] / "xfactor.py"


class WitnessReceipt(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.run = self.root / "run"
        self.config = self.root / "config.json"
        (self.root / "model.py").write_text(
            "import json, sys\n"
            "from pathlib import Path\n"
            "p = json.load(sys.stdin)\n"
            "with Path('calls').open('a') as log: print('model', file=log)\n"
            "print(json.dumps(dict(request_id=p['request_id'], strategy='try', claim='feasible',"
            "certificate={'weight': [9, 5, 8][p['remaining'] - 1], 'sample': [True, 1, '1']})))\n"
        )
        (self.root / "checker.py").write_text(
            "import json, sys\n"
            "from pathlib import Path\n"
            "p = json.load(sys.stdin)\n"
            "with Path('calls').open('a') as log: print('verifier', file=log)\n"
            "w = p['response']['certificate']['weight']\n"
            "print(json.dumps(dict(status='verified', detail='Feasible finite certificate',"
            "verified_claim=f'Weight {w} is feasible', progress_metric=dict(name='weight', scope='weights',"
            "direction='min', value=w))))\n"
        )
        self.cfg = dict(model=[sys.executable, "model.py"], verifier=[sys.executable, "checker.py"],
                        evidence_files=["checker.py"], verifier_scope="claim", memory=False)
        self.config.write_text(json.dumps(self.cfg))
        self.cli("start", "Minimize weight", "--steps", 3, "--run", self.run, "--config", self.config)

    def cli(self, *args, success=True):
        result = subprocess.run([sys.executable, ENGINE, *map(str, args)], capture_output=True, text=True)
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0)
        return result.stderr

    def snapshot(self):
        return {p: p.read_bytes() for p in (self.run / "state.json", self.run / "response.json", self.root / "calls")
                if p.exists()}

    def receipt(self, attempt):
        before = self.snapshot()
        result = self.cli("status", self.run, "--attempt", attempt)
        self.assertEqual(before, self.snapshot())
        return result

    def test_earlier_best_pending_checkpoint_and_repeated_delivery_are_read_only(self):
        done = self.cli("drive", self.run)
        self.assertEqual(self.cli("status", self.run), done)
        self.assertEqual(done["completed"], 3)
        self.cli("extend", self.run, 1)
        pending = self.cli("next", self.run)
        self.assertEqual(pending["checked_progress"]["best"], {"attempt": 2, "value": 5})
        state = json.loads((self.run / "state.json").read_bytes())
        response = state["history"][1]["response"]
        expected = dict(objective="Minimize weight", attempt=2, request_id=response["request_id"],
                        certificate=response["certificate"], evidence_status="current",
                        effective_check=state["history"][1]["check"])
        self.assertEqual(expected["effective_check"]["verifier_scope"], "claim")
        self.assertEqual(expected["certificate"], {"weight": 5, "sample": [True, 1, "1"]})
        # A process can stop after committing a response or during the next verifier invocation.
        for saved in (response, dict(response, request_id=pending["request_id"])):
            (self.run / "response.json").write_text(json.dumps(saved))
            self.assertEqual(self.receipt(2), expected)
            self.assertEqual(self.receipt(2), expected)
        self.assertEqual((self.root / "calls").read_text().splitlines(), ["model", "verifier"] * 3)
        before = self.snapshot()
        self.assertIn("existing research attempt", self.cli("status", self.run, "--attempt", 4, success=False))
        self.assertEqual(self.snapshot(), before)

    def test_drift_supersession_and_selected_recheck(self):
        self.cli("drive", self.run)
        checker = self.root / "checker.py"
        checker.write_text(checker.read_text() + "# changed\n")
        stale = self.receipt(2)
        self.assertEqual(stale["evidence_status"], "stale")
        self.assertEqual(stale["effective_check"]["status"], "unresolved")
        self.assertTrue(stale["effective_check"]["needs_recheck"])
        self.cli("equip", self.run, "--config", self.config)
        for attempt in (2, 3):
            prior = self.receipt(attempt)
            self.assertEqual(prior["evidence_status"], "superseded")
            self.assertEqual(prior["effective_check"]["status"], "unresolved")
        self.cli("recheck", self.run)
        self.assertEqual(self.receipt(3)["evidence_status"], "current")
        self.assertEqual(self.receipt(3).get("recheck"), 1)
        self.assertNotIn("recheck", self.receipt(2))
        self.assertEqual(self.receipt(2)["evidence_status"], "superseded")

    def test_unregistered_checker_identifies_the_recorded_verdict(self):
        self.cfg.pop("evidence_files")
        self.config.write_text(json.dumps(self.cfg))
        self.cli("equip", self.run, "--config", self.config)
        self.cli("drive", self.run)
        item = self.receipt(2)
        self.assertEqual(item["evidence_status"], "unregistered")
        self.assertEqual(item["effective_check"]["status"], "unresolved")
        self.assertEqual(item["recorded_check"]["status"], "verified")
        self.assertEqual(item["recorded_check"]["verifier_scope"], "claim")
