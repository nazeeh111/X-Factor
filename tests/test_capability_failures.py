import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CORE = [sys.executable, str(ROOT / "xfactor.py")]
PRIVATE = "PRIVATE_LEARNER_RESPONSE"
RAW = "RAW_LOG_NOT_FOR_RESEARCH"
NOTE = "Residual case is outside the fixture domain; use a bounded counterexample test."


class CapabilityFailures(unittest.TestCase):
    def setUp(self):
        directory = ROOT / "tests" / ".runs"
        directory.mkdir(exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=directory)
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.run = self.base / "run"

    def command(self, *args, payload=None, succeeds=True):
        result = subprocess.run([*CORE, *map(str, args)], text=True, capture_output=True,
                                input=json.dumps(payload) if payload is not None else "")
        if succeeds:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
        return result

    def cli(self, *args, **kwargs):
        return json.loads(self.command(*args, **kwargs).stdout)

    def start(self, stdout, code=9):
        tool = self.base / "tool.py"
        tool.write_text("import sys\nprint(" + repr(stdout) + ")\nprint(" + repr(RAW) +
                        ", file=sys.stderr)\nraise SystemExit(" + str(code) + ")\n")
        config = self.base / "config.json"
        config.write_text(json.dumps({"capabilities": {"experiment": {
            "argv": [sys.executable, str(tool)], "description": "Neutral local fixture"}}}))
        self.cli("start", "Inspect a finite fixture", "--run", self.run, "--config", config,
                 "--steps", 3)
        # Neither the research process nor a failed capability should read local learner state.
        practice = self.run / ".learner-practice"
        practice.mkdir()
        (practice / "session.json").write_text(json.dumps({"response": PRIVATE}))

    def submit(self):
        packet = self.cli("next", self.run)
        response = dict(request_id=packet["request_id"], strategy="Discriminate remaining cases",
                        claim="No finding yet", tool_call={"name": "experiment", "input": {}})
        check = self.cli("submit", self.run, "-", payload=response)
        # Replaying the committed submission cannot charge the budget twice.
        self.assertEqual(self.cli("submit", self.run, "-", payload=response), check)
        self.assertEqual(self.cli("status", self.run)["completed"], 1)
        return check

    def research_exports(self):
        # Each CLI is a new process; only the run artifact can carry the note forward.
        return [self.command("report", self.run).stdout,
                json.dumps(self.cli("next", self.run)),
                (self.run / "state.json").read_text()]

    def test_raw_diagnostics_remain_ephemeral(self):
        self.start(RAW)
        check = self.submit()
        self.assertEqual(check, {"status": "unresolved", "detail":
            "Research tool experiment failed (exit 9). Inspect the tool or change approach."})
        for export in self.research_exports():
            self.assertNotIn(RAW, export)
            self.assertNotIn(PRIVATE, export)

    def test_opt_in_note_survives_fresh_process_without_other_output(self):
        self.start(json.dumps({"research_failure": NOTE, "raw_log": RAW, "learner": PRIVATE}))
        check = self.submit()
        self.assertEqual(check["status"], "unresolved")
        self.assertIn("exit 9", check["detail"])
        self.assertIn("Tool-reported failure (unverified): " + NOTE, check["detail"])
        for export in self.research_exports():
            self.assertIn(NOTE, export)
            self.assertNotIn(RAW, export)
            self.assertNotIn(PRIVATE, export)

    def test_note_bound_and_malformed_oversized_or_nontext_fallback(self):
        for index, value in enumerate(["not JSON", '{"research_failure": "unterminated',
                      json.dumps({"research_failure": ""}),
                      json.dumps({"research_failure": 3}),
                      json.dumps({"research_failure": NOTE, "padding": "x" * (1024 * 1024)})]):
            with self.subTest(value=value[:80]):
                self.run = self.base / ("invalid-" + str(index))
                self.start(value)
                check = self.submit()
                self.assertNotIn("Tool-reported failure", check["detail"])
        self.run = self.base / "bounded-note"
        self.start(json.dumps({"research_failure": "  " + "x" * 900 + "  "}))
        check = self.submit()
        self.assertTrue(check["detail"].endswith("x" * 800))
        self.assertFalse(check["detail"].endswith("x" * 801))

    def test_verifier_nonzero_does_not_accept_capability_note(self):
        self.start(json.dumps({"research_failure": NOTE}))
        config = self.base / "verifier.json"
        config.write_text(json.dumps({"verifier": [sys.executable, str(self.base / "tool.py")]}))
        self.cli("equip", self.run, "--config", config)
        pending = self.cli("next", self.run)
        response = dict(request_id=pending["request_id"], strategy="Propose a certificate",
                        claim="Open candidate", certificate={"case": 1})
        self.command("submit", self.run, "-", payload=response, succeeds=False)
        self.assertEqual(self.cli("status", self.run)["completed"], 0)
        self.assertEqual(self.cli("next", self.run), pending)
        self.assertNotIn(NOTE, (self.run / "state.json").read_text())

    def test_model_temporary_exit_keeps_same_pending_id_and_budget(self):
        self.start(json.dumps({"research_failure": NOTE}))
        model = self.base / "model.py"
        model.write_text("import sys,json\nfrom pathlib import Path\np=json.load(sys.stdin)\n"
                         "with Path('calls').open('a') as out: print(p['request_id'], file=out)\n"
                         "raise SystemExit(75)\n")
        config = self.base / "config.json"
        cfg = json.loads(config.read_text())
        cfg["model"] = [sys.executable, str(model)]
        config.write_text(json.dumps(cfg))
        self.cli("equip", self.run, "--config", config)
        pending = self.cli("next", self.run)
        for _ in range(2):
            self.command("drive", self.run, succeeds=False)
            self.assertEqual(self.cli("next", self.run), pending)
            self.assertEqual(self.cli("status", self.run)["completed"], 0)
        self.assertEqual((self.base / "calls").read_text().splitlines(), [pending["request_id"]] * 2)


if __name__ == "__main__":
    unittest.main()
