import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

import xfactor

ROOT = Path(xfactor.__file__).parent
EXAMPLE = ROOT / "examples" / "plug-in"


class RegisteredControls(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.example = self.folder / "route"
        shutil.copytree(EXAMPLE, self.example)
        self.config = self.example / "config.json"
        self.cfg = json.loads(self.config.read_text())
        self.cfg.update(verifier_controls="controls.json")
        self.cfg["evidence_files"].append("controls.json")
        self.config.write_text(json.dumps(self.cfg))

    def run_route(self):
        run = self.folder / "run"
        cmd = [ROOT / "research", "--config", self.config, "--goal-file", self.example / "objective.txt",
               "--run", run, "--steps", "2"]
        # The two rounds include multiple independent controls. The engine keeps its own deadlines.
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads((run / "state.json").read_text())

    def test_declared_controls_run_before_acceptance_and_are_digest_bound(self):
        state = self.run_route()
        check = state["history"][-1]["check"]
        self.assertEqual(state["status"], "verified")
        self.assertEqual(check["verifier_controls"], {"file": "controls.json", "passed": 3, "total": 3})
        self.assertEqual(set(check["evidence_sha256"]), set(self.cfg["evidence_files"]))
        package = self.folder / "finding.zip"
        subprocess.run([ROOT / "research", "--export", self.folder / "run", "--attempt", "2", "--test-replay", "--out", package],
                       check=True, capture_output=True, timeout=120)
        detached = self.folder / "elsewhere"
        with ZipFile(package) as files:
            files.extractall(detached)
        manifest = json.loads((detached / "manifest.json").read_bytes())
        expected = manifest["verifier_controls"]["cases"]
        self.assertEqual(len(expected), 3)
        for case in expected:
            result = subprocess.check_output(manifest["replay"]["argv"],
                input=(detached / case["request"]).read_bytes(), cwd=detached / manifest["replay"]["cwd"])
            self.assertEqual(json.loads(result)["status"], case["expected_status"])
        with (self.example / "controls.json").open("a") as out:
            out.write(" ")
        self.assertTrue(xfactor.current_evidence(check, state)["needs_recheck"])

    def test_false_positive_checker_with_forged_receipt_cannot_promote_the_candidate(self):
        script = self.example / "check.py"
        script.write_text('import json\nprint(json.dumps({"status":"verified","detail":"ok",'
                          '"verified_claim":"Every route is optimal","verifier_controls":{"passed":30}}))\n')
        state = self.run_route()
        self.assertEqual(state["status"], "exhausted")
        check = state["history"][-1]["check"]
        self.assertEqual(check["status"], "unresolved")
        self.assertNotIn("verified_claim", check)
        self.assertEqual(check["verifier_controls"]["failed_case"], 3)

    def test_always_rejecting_checker_is_identified_before_its_diagnosis_is_reused(self):
        script = self.example / "check.py"
        script.write_text('import json\nprint(json.dumps({"status":"unresolved","detail":"Wrong envelope"}))\n')
        state = self.run_route()
        check = state["history"][-1]["check"]
        self.assertEqual(state["status"], "exhausted")
        self.assertEqual(check["verifier_controls"]["failed_case"], 1)
        self.assertIn("Minimum and matching lower bound", check["detail"])
        self.assertNotIn("Wrong envelope", check["detail"])

    def test_missing_negative_and_unregistered_manifests_cannot_authorize_a_result(self):
        self.cfg["verifier_controls"] = "other.json"
        self.config.write_text(json.dumps(self.cfg))
        with self.assertRaisesRegex(ValueError, "registered"):
            xfactor.configuration(self.config)
        self.cfg["verifier_controls"] = "controls.json"
        self.config.write_text(json.dumps(self.cfg))
        manifest = self.example / "controls.json"
        suite = json.loads(manifest.read_text())
        suite["cases"].pop()
        manifest.write_text(json.dumps(suite))
        state = dict(config=self.cfg, cwd=str(self.example), objective=(self.example / "objective.txt").read_text())
        with self.assertRaisesRegex(ValueError, "positive and a negative"):
            xfactor.verify(state, {"certificate": suite["cases"][0]["certificate"]})


if __name__ == "__main__":
    unittest.main()
