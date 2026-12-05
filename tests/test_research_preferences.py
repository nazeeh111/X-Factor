"""Check saved research choices at the launcher, not just in its profile."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ENGINE = Path(__file__).resolve().parents[1]


class ResearchPreferences(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.project = Path(area.name).resolve()
        self.nested = self.project / "work"
        self.nested.mkdir()
        (self.project / "config.json").write_text(json.dumps({"memory": False}))

    def cli(self, program, *args, cwd=None, reply=None, check=True):
        return subprocess.run([sys.executable, "-B", str(ENGINE / program), *map(str, args)],
                              cwd=cwd or self.project, input=json.dumps(reply) if reply else "",
                              text=True, capture_output=True, check=check)

    def test_saved_budget_and_follow_up_survive_resume_without_changing_the_goal(self):
        self.cli("research", "--setup", "--project", self.project, "--effort", "custom",
                 "--max-rounds", "3", "--follow-up", "related", "--knowledge", "isolated")
        goal = "Investigate the original question."
        packet = json.loads(self.cli("research", "--native", "--config", self.project / "config.json",
                                     goal, cwd=self.nested).stdout)
        run, = (self.project / "research-runs").iterdir()
        self.assertEqual(packet["remaining"], 3)
        self.assertEqual(packet["follow_up"], "related")
        self.cli("xfactor.py", "submit", run, "-", reply=dict(request_id=packet["request_id"],
                 strategy="Test the first premise", claim="Only a restricted result is known."))
        self.cli("research", "--setup", "--project", self.project, "--follow-up", "focused",
                 "--effort", "efficient")
        again = json.loads(self.cli("research", "--resume", run).stdout)
        self.assertEqual((again["objective"], again["follow_up"], again["remaining"]), (goal, "related", 2))
        self.assertIn("own claim and evidence", again["instructions"])
        new = json.loads(self.cli("research", "--native", "--config", self.project / "config.json", goal).stdout)
        self.assertEqual((new["follow_up"], new["remaining"]), ("focused", 2))
        self.assertIn("only if it helps answer", new["instructions"])

    def test_a_working_note_can_be_the_only_input(self):
        note = self.project / "notes.md"
        note.write_text("The null predictor fits the first trial. Can it explain the held-out result?")
        run = self.project / "ongoing"
        packet = json.loads(self.cli("research", "--native", "--context-file", note, "--run", run).stdout)
        self.assertEqual(packet["objective_origin"], "working_note")
        self.assertEqual(packet["user_context"][0]["text"], note.read_text())
        self.assertIn("state your interpretation", packet["instructions"])
        again = json.loads(self.cli("research", "--resume", run).stdout)
        self.assertEqual(again["request_id"], packet["request_id"])
        self.assertNotEqual(self.cli("research", "--native", check=False).returncode, 0)

    def test_invalid_context_can_be_corrected_and_retried_at_the_same_path(self):
        run = self.project / "an-existing-project"
        note = self.project / "notes.md"
        note.write_text("   ")
        args = ["--native", "--context-file", note, "--run", run, "Investigate the residual."]
        rejected = self.cli("research", *args, check=False)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertFalse((run / "runtime.json").exists())
        note.write_text("The residual changes sign above 20 C.")
        packet = json.loads(self.cli("research", *args).stdout)
        self.assertEqual(packet["user_context"][0]["text"], note.read_text())

    def test_new_constraint_limits_name_matched_checker_at_launch_and_on_resume(self):
        note = "Study positive triples only."
        goal = "Represent 1 as a sum of three integer cubes."
        coverage = {area: {"status": "limited", "detail": "Finite arithmetic control."}
                    for area in ("literature", "status", "overlap")}
        for when in ("initial", "midway", "old-run"):
            run = self.project / when
            args = ["--native", "--run", run, "--learning", "off", "--involvement", "autonomous"]
            if when == "initial":
                args.extend(["--context", note])
            packet = json.loads(self.cli("research", *args, goal).stdout)
            if when == "old-run":
                for name in ("state.json", "runtime.json"):
                    path = run / name
                    data = json.loads(path.read_text())
                    data.get("config", data).pop("verifier_origin", None)
                    path.write_text(json.dumps(data))
            if when != "initial":
                packet = json.loads(self.cli("research", "--resume", run, "--context", note).stdout)
            self.assertEqual(packet["verifier_scope"], "claim")
            reply = dict(request_id=packet["request_id"], strategy="Check a signed representation",
                         claim="A signed representation exists", certificate=[1, 0, 0],
                         research_check=dict(phase="intake", scope="Arithmetic case", coverage=coverage, sources=[]))
            check = json.loads(self.cli("xfactor.py", "submit", run, "-", reply=reply).stdout)
            self.assertEqual((check["status"], check["verifier_scope"]), ("verified", "claim"))
            self.assertEqual(json.loads(self.cli("xfactor.py", "status", run).stdout)["status"], "active")

    def test_run_override_can_use_sources_authorized_by_the_supplied_config(self):
        source = self.project / "shared"
        source.mkdir()
        config = self.project / "custom.json"
        config.write_text(json.dumps({"knowledge": "authorized", "knowledge_projects": [str(source)]}))
        run = self.project / "run"
        self.cli("research", "--native", "--config", config, "--knowledge", "authorized", "--run", run,
                 "Check a previous project measurement.")
        saved = json.loads((run / "state.json").read_text())["config"]
        self.assertEqual(saved["knowledge_projects"], [str(source)])
        self.assertEqual(saved["knowledge"], "authorized")

    def test_native_and_command_respect_the_configured_limits(self):
        worker = self.project / "respond.py"
        worker.write_text("import json,sys\nfrom pathlib import Path\n"
                          "p=json.loads(sys.stdin.read().split('\\n\\n',1)[1])\n"
                          "with Path('calls').open('a') as f: print(p['remaining'], file=f)\n"
                          "print(json.dumps(dict(strategy='Check a premise',claim='Open')))\n")
        for i, flags in enumerate((("--effort", "efficient"), ("--effort", "maximum", "--steps", "2"))):
            result = json.loads(self.cli("research", "Find a proof", "--config", self.project / "config.json",
                                         "--run", self.project / str(i), *flags,
                                         "--model", sys.executable, str(worker)).stdout)
            self.assertEqual((result["status"], result["completed"]), ("exhausted", 2))
        self.assertEqual((self.project / "calls").read_text().splitlines(), ["2", "1", "2", "1"])
        for preset, cap in (("balanced", 4), ("maximum", 12)):
            data = self.cli("research", "--native", "--config", self.project / "config.json",
                            "--effort", preset, "Estimate a bound")
            self.assertEqual(json.loads(data.stdout)["remaining"], cap)
        invalid = self.cli("research", "--effort", "custom", "--run", self.project / "invalid",
                           "Count possibilities", check=False)
        self.assertNotEqual(invalid.returncode, 0)
        self.assertFalse((self.project / "invalid/state.json").exists())


if __name__ == "__main__":
    unittest.main()
