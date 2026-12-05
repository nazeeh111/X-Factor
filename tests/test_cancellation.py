"""Exercise cancellation through separate launcher, host and verifier processes."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parents[1]


class Cancellation(unittest.TestCase):
    def setUp(self):
        parent = ROOT / "tests" / ".runs"
        parent.mkdir(exist_ok=True)
        directory = tempfile.TemporaryDirectory(dir=parent, ignore_cleanup_errors=True)
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name)
        self.run = self.base / "run"

    def command(self, *args):
        return subprocess.run(list(map(str, args)), text=True, capture_output=True, timeout=10)

    def call(self, *args):
        result = self.command(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_idle_host_late_reply_and_handoff(self):
        packet = self.call(ROOT / "research", "--native", "--run", self.run, "Count a finite set")
        for _ in range(2):
            self.assertEqual(self.call(ROOT / "research", "--cancel", self.run)["status"], "cancelled")
        response = self.base / "late.json"
        response.write_text(json.dumps(dict(request_id=packet["request_id"], claim="Three", strategy="count")))
        result = self.command(sys.executable, ROOT / "xfactor.py", "submit", self.run, response)
        self.assertNotEqual(result.returncode, 0)
        status = self.call(ROOT / "research", "--resume", self.run)
        self.assertEqual((status["status"], status["completed"]), ("cancelled", 0))
        self.assertEqual(status["objective"], "Count a finite set")
        handoff = self.command(sys.executable, ROOT / "xfactor.py", "report", self.run, "--handoff")
        self.assertIn("cancelled", handoff.stdout)
        self.assertFalse((self.run / "response.json").exists())

    def test_cancellation_observes_current_evidence_on_a_finished_run(self):
        checker = self.base / "count.py"
        checker.write_text("print('{\"status\":\"verified\",\"detail\":\"One line\"}')")
        source = self.base / "rows"
        source.write_text("first\n")
        cfg = self.base / "config.json"
        cfg.write_text(json.dumps(dict(verifier=[sys.executable, checker.name], evidence_files=[source.name])))
        core = (sys.executable, ROOT / "xfactor.py")
        self.call(*core, "start", "Count rows", "--config", cfg, "--run", self.run)
        packet = self.call(*core, "next", self.run)
        reply = self.base / "reply.json"
        reply.write_text(json.dumps(dict(request_id=packet["request_id"], strategy="count", claim="one", certificate=1)))
        self.call(*core, "submit", self.run, reply)
        self.assertEqual(self.call(*core, "cancel", self.run)["status"], "verified")
        source.write_text("first\nsecond\n")
        self.assertEqual(self.call(*core, "cancel", self.run)["status"], "cancelled")
        self.assertTrue(self.call(*core, "status", self.run)["latest"]["needs_recheck"])

    def test_cancel_while_model_or_verifier_is_busy(self):
        for role in ("model", "verifier"):
            with self.subTest(role=role):
                folder = self.base / role
                folder.mkdir()
                run = folder / "run"
                adapter = folder / "adapter.py"
                adapter.write_text(
                    "import json, sys, time\nfrom pathlib import Path\n"
                    "p = json.load(sys.stdin)\nrole = sys.argv[1]\n"
                    "with Path('calls').open('a') as f: print(role, file=f)\n"
                    "if role == sys.argv[2]:\n"
                    "    Path('busy').touch()\n"
                    "    while not Path('release').exists(): time.sleep(.02)\n"
                    "if role == 'model': print(json.dumps(dict(request_id=p['request_id'], "
                    "strategy='enumerate', claim='Found three', certificate=3)))\n"
                    "else: print(json.dumps(dict(status='partial', detail='Checked prefix')))\n"
                )
                config = folder / "config.json"
                config.write_text(json.dumps({r: [sys.executable, adapter.name, r, role]
                                              for r in ("model", "verifier")}))
                proc = subprocess.Popen([str(ROOT / "research"), "--config", str(config), "--run",
                                         str(run), "Count a finite set"], text=True,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                try:
                    deadline = time.monotonic() + 8
                    while not (folder / "busy").exists() and time.monotonic() < deadline:
                        time.sleep(.02)
                    self.assertTrue((folder / "busy").exists())
                    before = (run / "state.json").read_bytes()
                    progress = self.call(ROOT / "research", "--progress", run)
                    self.assertEqual(progress["status"], "active")
                    self.assertEqual(progress["completed_rounds"], 0)
                    self.assertEqual(progress["command_timeout_seconds"], 60)
                    self.assertEqual(before, (run / "state.json").read_bytes())
                    receipt = self.call(ROOT / "research", "--cancel", run)
                    self.assertIn(receipt["status"], {"cancellation_requested", "cancelled"})
                finally:
                    (folder / "release").touch()
                    stdout, stderr = proc.communicate(timeout=8)
                self.assertEqual(proc.returncode, 0, stderr)
                self.assertEqual(json.loads(stdout)["status"], "cancelled")
                calls = ["model"] if role == "model" else ["model", "verifier"]
                self.assertEqual((folder / "calls").read_text().splitlines(), calls)
                status = self.call(ROOT / "research", "--resume", run)
                self.assertEqual(status["completed"], int(role == "verifier"))
                if role == "verifier":
                    self.assertEqual(status["latest"]["detail"], "Checked prefix")
