import errno
import json
import os
from pathlib import Path
import pty
import select
import signal
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
CUBES = "Sum of three cubes for 42"


class LearningSchedule(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.run_dir = self.root / "run"

    def cli(self, script, *args, success=True):
        result = subprocess.run([sys.executable, ROOT / script, *args],
                                stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                timeout=10)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result

    def state(self):
        return json.loads((self.run_dir / "state.json").read_text())

    def terminal(self, *args, choice=None, cwd=None, expected=0):
        master, slave = pty.openpty()
        env = os.environ.copy()
        env.pop("CODEX_THREAD_ID", None)
        with subprocess.Popen([sys.executable, ROOT / "research", *args], cwd=cwd or self.root, env=env,
                              stdin=slave, stdout=slave, stderr=slave) as process:
            os.close(slave)
            output = b""
            sent = False
            deadline = time.monotonic() + 8
            try:
                while time.monotonic() < deadline:
                    if not select.select([master], [], [], 0.2)[0]:
                        continue
                    try:
                        chunk = os.read(master, 8192)
                    except OSError as exc:
                        if exc.errno == errno.EIO:
                            break
                        raise
                    if not chunk:
                        break
                    output += chunk
                    if choice is not None and not sent and b"[off]:" in output:
                        os.write(master, choice)
                        sent = True
                if process.poll() is None:
                    process.wait(timeout=2)
                self.assertEqual(process.returncode, expected, output.decode())
            finally:
                os.close(master)
                if process.poll() is None:
                    process.kill()
        if choice is not None:
            self.assertTrue(sent, output.decode())
        return output.decode()

    def test_schedule_matrix_on_established_result(self):
        for mode, expected in {"off": (0, 0), "throughout": (1, 0),
                               "end": (0, 1), "both": (1, 1)}.items():
            with self.subTest(mode=mode):
                self.run_dir = self.root / mode
                result = self.cli("research", CUBES, "--run", self.run_dir,
                                  "--native", "--learning", mode)
                output = json.loads(result.stdout)
                self.assertEqual(output["status"], "verified")
                self.assertEqual(self.state().get("learning", "off"), mode)
                self.assertEqual(result.stderr.count("## Learning milestone"), expected[0])
                self.assertEqual(result.stderr.count("## Learning recap"), expected[1])
                self.assertEqual(result.stderr.count("**Explain it yourself**"), expected[0])
                if mode != "off":
                    self.assertIn("#/history/0", result.stderr)
                    self.assertNotIn("**Next test**", result.stderr)
                    self.assertNotIn("SHA-256", result.stderr)
                if expected[1]:
                    recap = result.stderr.split("## Learning recap", 1)[1].strip()
                    self.assertTrue(recap.startswith("**Current assessment** — verified. "
                                                     "There exist three integers whose cubes sum to 42."))
                    self.assertNotIn("Explain it yourself", recap)
                    self.assertEqual(recap.count("There exist three integers whose cubes sum to 42."), 1)

    def test_route_milestone_links_the_observation_and_recap_names_the_network(self):
        fixture = ROOT / "examples" / "plug-in"
        result = self.cli("research", "--goal-file", fixture / "objective.txt",
                          "--config", fixture / "config.json", "--run", self.run_dir, "--learning", "both")
        first, rest = result.stderr.split("## Learning milestone · attempt 2", 1)
        recap = rest.split("## Learning recap", 1)[1]
        state_uri = (self.run_dir / "state.json").resolve().as_uri()
        self.assertIn(f"[Open the tool observation]({state_uri}#/history/0/check/observation)", first)
        self.assertEqual(self.state()["history"][0]["check"]["observation"]["cost"], 7)
        self.assertNotIn('"labels"', first)
        self.assertIn(f"[Objective]({state_uri}#/objective)", recap)
        self.assertIn("network.json", recap)
        self.assertLess(recap.index("minimum total route cost from S to T is 7"), recap.index("[Objective]"))
        self.assertEqual(result.stderr.count("**Explain it yourself**"), 2)

    def test_terminal_choice_then_resume_without_a_second_prompt(self):
        (self.root / ".git").mkdir()
        folder = self.root / "experiments"
        folder.mkdir()
        output = self.terminal(CUBES, "--run", self.run_dir, "--native", choice=b"4\n2\nno\n", cwd=folder)
        self.assertEqual(output.count("How would you like to learn"), 1)
        self.assertEqual(output.count("How involved would you like"), 1)
        settings = self.root / ".x-factor/preferences.json"
        saved = settings.read_bytes()
        self.assertEqual(json.loads(saved), {"version": 2, "learning": "both", "involvement": "updates", "study_open": "manual"})
        self.assertFalse((folder / ".x-factor").exists())
        self.assertFalse((self.root / ".agents").exists())
        for descriptor in ("1. Off", "2. Throughout", "3. At the end", "4. Both"):
            self.assertIn(descriptor, output)
        self.assertEqual(self.state()["learning"], "both")
        self.assertIn("Learning milestone", output)
        self.assertIn("Learning recap", output)
        resumed = self.terminal("--resume", self.run_dir)
        self.assertNotIn("How would you like to learn", resumed)
        self.assertNotIn("Learning milestone", resumed)
        self.assertNotIn("Learning recap", resumed)
        bypass = self.terminal(CUBES, "--run", self.root / "explicit", "--native", "--learning", "off")
        self.assertNotIn("How would you like to learn", bypass)
        self.assertEqual(settings.read_bytes(), saved)
        next_run = self.root / "second"
        repeated = self.terminal(CUBES, "--native", "--run", next_run)
        self.assertNotIn("How would you like to learn", repeated)
        self.assertNotIn("How involved would you like", repeated)
        state = json.loads((next_run / "state.json").read_text())
        self.assertEqual((state["learning"], state["involvement"]), ("both", "updates"))

    def test_first_run_cancellation_leaves_no_saved_choices_or_run(self):
        output = self.terminal(CUBES, "--native", "--run", self.run_dir, choice=b"3\n\x04", expected=1)
        self.assertIn("Preference setup stopped.", output)
        self.assertFalse((self.root / ".x-factor/preferences.json").exists())
        self.assertFalse(self.run_dir.exists())

    def test_noninteractive_default_and_old_run(self):
        output = self.cli("research", CUBES, "--run", self.run_dir, "--native")
        self.assertNotIn("How would you like to learn", output.stderr)
        self.assertNotIn("## Learning", output.stderr)
        self.assertEqual(self.state()["learning"], "off")
        legacy = self.state()
        legacy.pop("learning")
        (self.run_dir / "state.json").write_text(json.dumps(legacy))
        self.assertNotIn("## Learning", self.cli("research", "--resume", self.run_dir).stderr)
        result = self.cli("integrations/passes.py", "lesson", self.run_dir, "--answers")
        self.assertIn((ROOT / "integrations/three_cubes.py").as_uri(), result.stdout)
        self.assertIn("Worked guidance", result.stdout)
        self.assertIn("replace the first entry", result.stdout)
        first = self.state()["history"][0]["response"]["certificate"][0]
        self.assertIn(f"new sum is {42 + 3 * first**2 + 3 * first + 1}", result.stdout)
        result = self.cli("research", "--resume", self.run_dir, "--learning", "end")
        self.assertNotIn("Learning recap", result.stderr)
        self.assertEqual(self.state()["learning"], "end")

    def test_checkpoint_failure_recovers_and_teaching_stays_out_of_verifier(self):
        ready = self.root / "ready"
        verifier = self.root / "verifier.py"
        verifier.write_text(
            "import json, pathlib, sys\n"
            "packet = json.load(sys.stdin)\n"
            "assert 'learning_note' not in packet['response']\n"
            "if not pathlib.Path(sys.argv[1]).exists(): sys.exit(7)\n"
            "print(json.dumps({'status':'partial', 'detail':'Only the even case was checked.'}))\n"
        )
        config = self.root / "config.json"
        config.write_text(json.dumps({"verifier": [sys.executable, str(verifier), str(ready)]}))
        start = self.cli("research", "Test the parity principle", "--run", self.run_dir, "--steps", "1",
                         "--config", config, "--learning", "both")
        packet = json.loads(start.stdout)
        self.assertIn("learning", packet)
        self.assertNotIn("Learning recap", start.stderr)
        reply = self.root / "reply.json"
        reply.write_text(json.dumps({
            "request_id": packet["request_id"], "claim": "The parity principle.",
            "strategy": "Begin with even inputs.", "certificate": [],
            "sources": [{"url": "https://example.org/particular-proof"}],
            "learning_note": {"intuition": "Track how parity is preserved.",
                              "self_explanation": "What happens to an odd input?",
                              "next_test": "Try three.", "answer": "Track three through the rule."},
        }))
        failed = self.cli("xfactor.py", "submit", self.run_dir, reply, success=False)
        self.assertIn("returned non-zero exit status 7", failed.stderr)
        self.assertIn("Learning recap", failed.stderr)
        self.assertIn("No attempt has been committed yet", failed.stderr)
        self.assertNotIn("Learning milestone", failed.stderr)
        self.assertTrue((self.run_dir / "response.json").is_file())
        ready.touch()
        recovered = self.cli("research", "--resume", self.run_dir)
        self.assertIn("Learning milestone", recovered.stderr)
        self.assertIn("Learning recap", recovered.stderr)
        self.assertIn("Only the even case was checked", recovered.stderr)
        self.assertIn("Track how parity is preserved.", recovered.stderr)
        self.assertNotIn("https://example.org/particular-proof", recovered.stderr)
        self.assertEqual(recovered.stderr.count("**Explain it yourself**"), 1)
        self.assertNotIn("Track three through the rule.", recovered.stderr)
        self.assertFalse((self.run_dir / "response.json").exists())
        self.assertNotIn("learning_note", self.state()["history"][-1]["response"])
        self.assertEqual(json.loads(recovered.stdout)["status"], "exhausted")
        replay = self.cli("integrations/passes.py", "lesson", self.run_dir, "--kind",
                          "milestone", "--attempt", "1", "--answers").stdout
        self.assertIn("https://example.org/particular-proof", replay)
        self.assertIn("Track three through the rule.", replay)
        self.assertIn("optional model-generated exercise".capitalize(), replay)
        self.cli("xfactor.py", "equip", self.run_dir, "--config", config)
        self.assertEqual(self.state()["learning"], "both")
        check = self.cli("xfactor.py", "recheck", self.run_dir)
        self.assertIn("Learning milestone", check.stderr)
        self.assertIn("Learning recap", check.stderr)

    def test_interrupt_recaps_last_committed_checkpoint(self):
        started = self.root / "started"
        model = self.root / "model.py"
        model.write_text(
            "import json, pathlib, sys, time\n"
            "packet = json.load(sys.stdin)\n"
            "if packet['previous']:\n"
            "    pathlib.Path(sys.argv[1]).touch()\n"
            "    time.sleep(20)\n"
            "print(json.dumps({'request_id':packet['request_id'], 'strategy':'Try the smallest case',"
            " 'claim':'A candidate for the smallest case.'}))\n"
        )
        config = self.root / "config.json"
        config.write_text(json.dumps({"model": [sys.executable, str(model), str(started)]}))
        self.cli("xfactor.py", "start", "Investigate a bounded case", "--run",
                 self.run_dir, "--config", config, "--learning", "both")
        with subprocess.Popen([sys.executable, ROOT / "xfactor.py", "drive", self.run_dir],
                              start_new_session=True, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True) as process:
            try:
                deadline = time.monotonic() + 5
                while not started.exists() and process.poll() is None and time.monotonic() < deadline:
                    time.sleep(0.02)
                self.assertTrue(started.exists())
                os.killpg(process.pid, signal.SIGINT)
                output, error = process.communicate(timeout=5)
            finally:
                if process.poll() is None:
                    os.killpg(process.pid, signal.SIGKILL)
        self.assertEqual(process.returncode, 130, error)
        self.assertEqual(output, "")
        self.assertEqual(error.count("## Learning milestone"), 1)
        self.assertEqual(error.count("## Learning recap"), 1)
        self.assertIn("Interrupted. Resume", error)
        self.assertIn("1 committed attempt", error)
        self.assertEqual(len(self.state()["history"]), 1)
        self.assertIsNotNone(self.state()["pending"])

    def test_drift_displays_needs_recheck_in_the_lesson(self):
        evidence = self.root / "evidence.txt"
        evidence.write_text("original")
        config = self.root / "config.json"
        config.write_text(json.dumps({
            "evidence_files": [evidence.name],
            "verifier": [sys.executable, "-c",
                         'import json; print(json.dumps({"status":"verified","detail":"Checked the bound."}))'],
            "established": {"strategy": "Check the bound", "claim": "Bounded", "certificate": {"bound": 42}},
        }))
        done = self.cli("research", "Check a bound", "--run", self.run_dir, "--config", config,
                        "--learning", "both")
        self.assertIn("`bound` field 42 with 43", done.stderr)
        evidence.write_text("changed")
        replay = self.cli("integrations/passes.py", "lesson", self.run_dir).stdout
        self.assertIn("Run state: needs_recheck.", replay)
        self.assertIn("Current assessment** — unresolved", replay)
        self.assertIn("recorded verified", replay)
        self.assertNotIn("Run state: verified.", replay)
