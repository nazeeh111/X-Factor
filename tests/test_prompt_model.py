import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
MODEL = """
import json
from pathlib import Path
import subprocess
import sys
import time

intro, data = sys.stdin.read().split("\\n\\n", 1)
assert "only one JSON object" in intro
packet = json.loads(data)
assert "request_id" not in packet and "request_id," not in packet["instructions"]
assert packet["objective"] == "Check the café count"
assert sys.argv[1:] == ["--profile", "spaces ; $()"]
if Path("pause").exists():
    subprocess.Popen([sys.executable, "worker.py", "model"])
    while not Path("model.ready").exists():
        time.sleep(.01)
    Path("started").touch()
    time.sleep(30)
if Path("oversized").exists():
    sys.stdout.write("x" * (2 ** 20 + 723))
    sys.exit(0)
if Path("malformed").exists():
    print("not JSON")
    sys.exit(0)
if Path("retry").exists():
    sys.exit(75)

answer = {"strategy": "Test the single value", "claim": "The count is one", "certificate": 1}
coverage = {"status": "unavailable", "detail": "Local fixture has no source access."}
if packet.get("research_check", {}).get("required") == "intake":
    answer["research_check"] = {
        "phase": "intake", "scope": "Fixture only", "sources": [],
        "coverage": {area: coverage for area in ("literature", "status", "overlap")},
    }
elif "count" in packet.get("capabilities", {}) and not packet["previous"]:
    answer["tool_call"] = {"name": "count", "input": {}}
elif "count" in packet.get("capabilities", {}):
    assert packet["previous"][-1]["check"]["observation"] == {"count": 1}
print(json.dumps(answer))
"""


WORKER = """
import fcntl
from pathlib import Path
import sys
import time

name = sys.argv[1]
with Path(name + ".lock").open("w") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    Path(name + ".ready").touch()
    deadline = time.monotonic() + 10
    while not Path(name + ".release").exists() and time.monotonic() < deadline:
        time.sleep(.01)
    Path(name + ".survived").touch()
"""

SPAWN_WORKER = """
import subprocess
import sys
import time
from pathlib import Path

subprocess.Popen([sys.executable, "worker.py", role])
while not Path(role + ".ready").exists():
    time.sleep(.01)
"""


class PromptModel(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cwd = Path(temp.name)
        self.run = self.cwd / "run"
        (self.cwd / "model script.py").write_text(MODEL)
        (self.cwd / "worker.py").write_text(WORKER)
        self.start = [
            sys.executable, str(ROOT / "research"), "Check the café count",
            "--run", str(self.run), "--steps", "2", ]
        self.model = ["--model", sys.executable, "model script.py", "--profile", "spaces ; $()"]

    def cli(self, command, status=0):
        result = subprocess.run(command, cwd=self.cwd, capture_output=True, text=True, timeout=10)
        if status:
            self.assertEqual(result.returncode, status, result.stderr)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def state(self):
        return json.loads((self.run / "state.json").read_text())

    def resume(self, status=0):
        return self.cli([sys.executable, str(ROOT / "research"), "--resume", str(self.run)], status)

    def config(self, **values):
        config = self.cwd / "check.json"
        config.write_text(json.dumps(values))
        return ["--config", str(config)]

    def assert_worker_stopped(self, role):
        ready = self.cwd / f"{role}.ready"
        self.assertTrue(ready.exists())
        release = self.cwd / f"{role}.release"
        self.addCleanup(release.touch)
        with (self.cwd / f"{role}.lock").open("r") as lock:
            deadline = time.monotonic() + 2
            while True:
                try:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    self.assertLess(time.monotonic(), deadline, f"{role} worker is still running")
                    time.sleep(.02)
        self.assertFalse((self.cwd / f"{role}.survived").exists(),
                         f"{role} worker continued after its adapter ended")

    def test_plain_command_keeps_live_intake_and_needs_independent_checker(self):
        result = self.cli(self.start + self.model)
        self.assertEqual(result["status"], "exhausted")
        first, last = self.state()["history"]
        self.assertEqual(first["research"]["assessment"]["phase"], "intake")
        self.assertTrue(first["check"]["research_checkpoint"])
        self.assertEqual(last["check"]["detail"], "No independent verifier configured")
        self.assertEqual(self.state()["config"]["prompt_model"], self.model[1:])

    def test_existing_config_supplies_only_trusted_tools_and_checker(self):
        (self.cwd / "tool.py").write_text('role = "tool"\n' + SPAWN_WORKER + 'print("{\\"count\\": 1}")')
        (self.cwd / "check.py").write_text(
            'role = "verifier"\n' + SPAWN_WORKER +
            'import json, sys\n'
            'r = json.load(sys.stdin)["response"]\n'
            'assert r["certificate"] == 1 and r["request_id"].endswith("-2")\n'
            'print(json.dumps({"status": "verified", "detail": "Certificate equals one"}))\n'
        )
        options = self.config(
            model=["unused-legacy-command"],
            verifier=[sys.executable, "check.py"],
            capabilities={"count": {"argv": [sys.executable, "tool.py"], "description": "Fixture count"}},
        )
        result = self.cli(self.start + options + self.model)
        self.assertEqual(result["status"], "verified")
        self.assertEqual(result["completed"], 2)
        self.assertEqual(result["latest"]["detail"], "Certificate equals one")
        self.assert_worker_stopped("tool")
        self.assert_worker_stopped("verifier")

    def test_switching_model_replaces_its_working_directory(self):
        previous = self.cwd / "previous service"
        previous.mkdir()
        (previous / "original.py").write_text(
            'import json; print(json.dumps(dict(strategy="Count", claim="One", certificate=1)))'
        )
        (self.cwd / "verify.py").write_text(
            'import json,sys; assert json.load(sys.stdin)["response"]["certificate"] == 1; '
            'print(json.dumps(dict(status="verified", detail="Checked the count")))'
        )
        options = self.config(prompt_model=[sys.executable, "original.py"],
                              prompt_workdir=str(previous), verifier=[sys.executable, "verify.py"])
        self.assertEqual(self.cli(self.start + options)["status"], "verified")
        self.assertEqual(self.state()["config"]["prompt_workdir"], str(previous))

        replacement = self.start.copy()
        replacement[replacement.index("--run") + 1] = str(self.cwd / "replacement run")
        self.assertEqual(self.cli(replacement + options + self.model)["status"], "verified")
        self.assertEqual(self.state()["config"]["prompt_model"], [sys.executable, "original.py"])

    def test_missing_executable_fails_before_creating_run(self):
        result = self.cli(self.start + ["--model", "./no-such-model"], status=2)
        self.assertIn("executable not found", result)
        self.assertFalse(self.run.exists())

    def test_malformed_stdout_is_retained_and_never_checked(self):
        (self.cwd / "malformed").touch()
        result = self.cli(self.start + self.model)
        self.assertEqual(result["status"], "exhausted")
        for entry in self.state()["history"]:
            self.assertEqual(entry["origin"], "invalid model output")
            self.assertEqual(entry["check"]["status"], "unresolved")
            self.assertEqual((self.run / entry["check"]["raw_output"]).read_bytes(), b"not JSON\n")

    def test_oversized_stdout_retains_bounded_record(self):
        (self.cwd / "oversized").touch()
        result = self.cli(self.start + self.model)
        self.assertEqual(result["status"], "exhausted")
        for entry in self.state()["history"]:
            self.assertEqual(entry["origin"], "invalid model output")
            check = entry["check"]
            self.assertEqual(check["output_bytes"], 2 ** 20 + 723)
            self.assertEqual((self.run / check["raw_output"]).stat().st_size, 2 ** 20)

    def test_timeout_keeps_original_request_pending(self):
        marker = self.cwd / "pause"
        marker.touch()
        # Both Python interpreters must start and the worker must take its lock
        # before this deadline. The model then sleeps for 30s and the outer
        # command has a 10s limit. The short pre-start timeout is tested below.
        stderr = self.cli(self.start + self.config(timeout=3) + self.model, status=1)
        self.assertIn("timed out after 3", stderr)
        self.assertTrue((self.cwd / "started").exists())
        self.assert_worker_stopped("model")
        pending = self.state()["pending"]["request_id"]
        self.assertEqual(self.state()["history"], [])
        marker.unlink()
        self.resume()
        self.assertEqual(self.state()["config"]["timeout"], 3)
        self.assertEqual(self.state()["history"][0]["response"]["request_id"], pending)

    def test_timeout_override_resumes_the_exact_model_request(self):
        marker = self.cwd / "pause"
        marker.touch()
        result = self.cli(self.start + self.config(timeout=.03) + self.model, status=1)
        self.assertIn("timed out", result)
        self.assertIn("--resume", result)
        self.assertIn(str(self.run.resolve()), result)
        self.assertIn("--command-timeout SECONDS", result)
        self.assertNotIn("spaces ; $()", result)
        pending = self.state()["pending"]
        before = (self.run / "state.json").read_bytes()
        resume = [sys.executable, str(ROOT / "research"), "--resume", self.run, "--command-timeout"]
        for invalid in ("0", "-1", "inf", "nan", "86401"):
            self.cli(resume + [invalid, "--context", "new information"], status=2)
            self.assertEqual((self.run / "state.json").read_bytes(), before)
        marker.unlink()
        self.assertEqual(self.cli(resume + ["10"])["status"], "exhausted")
        state = self.state()
        self.assertEqual(state["steps"], 2)
        self.assertEqual(state["config"]["timeout"], 10)
        self.assertEqual(state["history"][0]["response"]["request_id"], pending["request_id"])
        self.assertEqual(len(state["timeout_changes"]), 1)
        change, = state["timeout_changes"]
        self.assertEqual((change["from_seconds"], change["to_seconds"], change["after_attempt"],
                          change["request_id"]), (.03, 10, 0, pending["request_id"]))
        self.assertEqual(json.loads((self.cwd / "check.json").read_bytes()), {"timeout":.03})
        self.assertEqual(self.cli(resume + ["15"])["status"], "exhausted")
        self.assertEqual(self.state(), state)

    def test_exit_75_keeps_original_request_pending(self):
        marker = self.cwd / "retry"
        marker.touch()
        self.cli(self.start + self.model, status=1)
        pending = self.state()["pending"]["request_id"]
        self.assertEqual(self.state()["history"], [])
        marker.unlink()
        self.resume()
        self.assertEqual(self.state()["history"][0]["response"]["request_id"], pending)

    def test_cancel_stops_the_model_group_without_waiting_for_a_reply(self):
        (self.cwd / "pause").touch()
        with subprocess.Popen(self.start + self.model, cwd=self.cwd, start_new_session=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
            try:
                deadline = time.monotonic() + 8
                while not (self.cwd / "started").exists() and time.monotonic() < deadline:
                    time.sleep(.02)
                self.assertTrue((self.cwd / "started").exists())
                request = self.state()["pending"]["request_id"]
                receipt = self.cli([sys.executable, str(ROOT / "research"), "--cancel", str(self.run)])
                self.assertIn(receipt["status"], ("cancellation_requested", "cancelled"))
                stdout, stderr = proc.communicate(timeout=4)
                self.assertEqual(proc.returncode, 0, stderr)
                self.assertEqual(json.loads(stdout)["status"], "cancelled")
            finally:
                if proc.poll() is None:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.communicate(timeout=5)
        self.assert_worker_stopped("model")
        self.assertEqual(self.state()["pending"]["request_id"], request)
        self.assertEqual(self.state()["history"], [])
        self.assertEqual(self.resume()["status"], "cancelled")

    def test_interrupt_keeps_original_request_pending(self):
        marker = self.cwd / "pause"
        marker.touch()
        with subprocess.Popen(self.start + self.model, cwd=self.cwd, start_new_session=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
            try:
                deadline = time.monotonic() + 5
                while not (self.cwd / "started").exists() and time.monotonic() < deadline:
                    time.sleep(.02)
                self.assertTrue((self.cwd / "started").exists())
                # Simulate terminal Ctrl-C reaching the entire process group.
                os.killpg(proc.pid, signal.SIGINT)
                _, stderr = proc.communicate(timeout=5)
                self.assertEqual(proc.returncode, 130, stderr)
            finally:
                if proc.poll() is None:
                    os.killpg(proc.pid, signal.SIGKILL)
        self.assert_worker_stopped("model")
        pending = self.state()["pending"]["request_id"]
        self.assertEqual(self.state()["history"], [])
        marker.unlink()
        self.resume()
        self.assertEqual(self.state()["history"][0]["response"]["request_id"], pending)
