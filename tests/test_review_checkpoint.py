"""Exercise review exports through the public submit, equip and recheck commands."""

from datetime import datetime, timezone
import json
import subprocess
import sys
import unittest

import test_manuscript as fixtures


class ReviewCheckpoint(unittest.TestCase):
    def setUp(self):
        self.run = fixtures.ManuscriptExport()
        self.run.setUp()
        self.addCleanup(self.run.doCleanups)
        self.command = [sys.executable, fixtures.ROOT / "integrations/passes.py", "review", self.run.run_dir]
        self.source = dict(url="https://registry.test/routes", version="1", title="Route registry",
                           accessed_on=datetime.now(timezone.utc).date().isoformat(), observation="Fixture")

    def check_both(self, *, certificate=None, claim=None, error=None):
        for flags in ([], ["--evidence-first"]):
            with self.subTest(flags=flags):
                result = subprocess.run([*self.command, *flags], text=True, capture_output=True)
                if error is not None:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(error, result.stderr)
                    continue
                self.assertEqual(result.returncode, 0, result.stderr)
                packet = json.loads(result.stdout)
                self.assertEqual(packet["certificate"], certificate)
                if flags:
                    self.assertNotIn("proposition", packet)
                else:
                    self.assertEqual(packet["proposition"], claim)

    def test_novelty_checkpoint_keeps_latest_candidate_including_rejections(self):
        self.run.start(live_research=True, verifier_scope="claim")
        self.run.submit(research_check=self.run.assessment("intake", [self.source]), claim="First candidate",
                        certificate=fixtures.CERTIFICATE)
        self.run.submit(novelty_review=fixtures.STATEMENT)
        self.check_both(certificate=fixtures.CERTIFICATE, claim="First candidate")
        self.run.submit(research_check=self.run.assessment("novelty", [self.source], candidate=fixtures.STATEMENT),
                        claim="Rejected candidate", certificate={"cost": 0})
        self.run.submit(novelty_review=fixtures.STATEMENT)
        self.check_both(certificate={"cost": 0}, claim="Rejected candidate")

    def test_tool_call_keeps_unverified_candidate_and_rechecks_under_current_config(self):
        capability = {"read": dict(argv=[sys.executable, "-c", "print('{}')"], description="Read")}
        self.run.start(verifier=[], capabilities=capability)
        observe = dict(tool_call={"name": "read", "input": {}})
        self.run.submit(**observe)
        self.check_both(error="committed candidate")
        self.run.submit(claim="Untested candidate", certificate=fixtures.CERTIFICATE)
        self.run.submit(**observe)
        candidate = dict(certificate=fixtures.CERTIFICATE, claim="Untested candidate")
        self.check_both(**candidate)

        config = json.loads(self.run.config.read_text())
        config["verifier"] = [sys.executable, "check.py"]
        self.run.config.write_text(json.dumps(config))
        self.run.cli("xfactor.py", "equip", self.run.run_dir, "--config", self.run.config)
        self.check_both(error="recheck attempt 2")
        self.run.cli("xfactor.py", "recheck", self.run.run_dir, "--attempt", "2")
        self.check_both(**candidate)
        network = self.run.directory / "network.json"
        network.write_bytes(network.read_bytes() + b"\n")
        self.check_both(error="changed")
        self.run.cli("xfactor.py", "recheck", self.run.run_dir, "--attempt", "2")
        self.check_both(**candidate)

    def test_reconfiguration_at_the_submission_boundary_requires_its_own_recheck(self):
        self.run.start(verifier_scope="claim")
        self.run.submit(claim="First candidate", certificate=fixtures.CERTIFICATE)
        self.run.submit(claim="Newer candidate", certificate={"cost": 0})
        # An unchanged retry keeps both checks. A new verifier scope retires them.
        self.run.cli("xfactor.py", "equip", self.run.run_dir, "--config", self.run.config)
        self.check_both(certificate={"cost": 0}, claim="Newer candidate")
        settings = json.loads(self.run.config.read_bytes())
        self.run.config.write_text(json.dumps(dict(settings, verifier_scope="objective")))
        self.run.cli("xfactor.py", "equip", self.run.run_dir, "--config", self.run.config)
        self.run.cli("xfactor.py", "recheck", self.run.run_dir, "--attempt", "1")
        self.check_both(error="recheck attempt 2")
        self.run.cli("xfactor.py", "recheck", self.run.run_dir, "--attempt", "2")
        self.run.cli("xfactor.py", "recheck", self.run.run_dir, "--attempt", "1")
        self.check_both(certificate={"cost": 0}, claim="Newer candidate")
