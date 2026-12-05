"""Drive a project-relative checker through the public file-mailbox interface."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ENGINE = Path(__file__).resolve().parents[1]
EXAMPLE = ENGINE / "examples/plug-in"


class MailboxConfig(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name).resolve()
        self.run = self.project / "run"
        self.mailbox = self.project / "inbox with spaces"
        self.config = self.project / "checker/config.json"
        inputs = self.config.parent / "inputs"
        inputs.mkdir(parents=True)
        for name in ("objective.txt", "network.json", "check.py"):
            shutil.copyfile(EXAMPLE / name, inputs / name)
        self.settings = {"workdir": "inputs", "verifier": [sys.executable, "check.py"],
                         "evidence_files": ["objective.txt", "network.json", "check.py"], "timeout": 1.5}
        self.config.write_text(json.dumps(self.settings))
        self.start = [str(ENGINE / "research"), "--config", str(self.config), "--mailbox", self.mailbox.name,
                      "--goal-file", str(inputs / "objective.txt"), "--run", str(self.run), "--steps", "2",
                      "--learning", "off", "--involvement", "autonomous"]

    def answer(self, request, cost, route, labels):
        packet = {"request_id": request["request_id"], "strategy": "Check the route and edge labels.",
                  "claim": f"The minimum cost is {cost}.", "certificate": {"cost": cost, "route": route,
                  "labels": dict(zip("SABT", labels))}}
        subprocess.run([sys.executable, str(ENGINE / "integrations/mailbox.py"), "answer", self.mailbox],
                       input=json.dumps(packet), text=True, capture_output=True, check=True)

    def test_resume_after_published_answer(self):
        self.check_resume(preanswered=True)

    def test_resume_while_responder_is_still_working(self):
        self.check_resume(preanswered=False)

    def check_resume(self, preanswered):
        # A slow/disconnected host returns after the original adapter deadline.
        halted = subprocess.run(self.start, cwd=self.project, capture_output=True, timeout=10)
        self.assertNotEqual(halted.returncode, 0)
        first_path, = self.mailbox.glob("*.request.json")
        first = json.loads(first_path.read_bytes())
        state = json.loads((self.run / "state.json").read_bytes())
        self.assertEqual(state["pending"]["request_id"], first["request_id"])
        self.assertFalse(state["history"])
        subprocess.run([sys.executable, str(ENGINE / "xfactor.py"), "extend", self.run, "1"],
                       cwd=self.project, capture_output=True, check=True)
        if preanswered:
            self.answer(first, 8, ["S", "A", "T"], [0, 2, 3, 8])

        with subprocess.Popen([str(ENGINE / "research"), "--resume", str(self.run)], cwd=self.project,
                              text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as running:
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline and running.poll() is None:
                if not preanswered and json.loads(first_path.read_bytes())["remaining"] == first["remaining"] + 1:
                    self.answer(first, 8, ["S", "A", "T"], [0, 2, 3, 8])
                    preanswered = True
                others = set(self.mailbox.glob("*.request.json")) - {first_path}
                if others:
                    second = json.loads(others.pop().read_bytes())
                    self.assertNotEqual(first["request_id"], second["request_id"])
                    self.answer(second, 7, ["S", "A", "B", "T"], [0, 2, 3, 7])
                    break
                time.sleep(0.02)
            stdout, stderr = running.communicate(timeout=10)
        self.assertEqual(running.returncode, 0, stderr)
        self.assertEqual(json.loads(first_path.read_bytes()), {**first, "remaining": first["remaining"] + 1})
        self.assertEqual(json.loads(stdout)["status"], "verified")
        state = json.loads((self.run / "state.json").read_bytes())
        self.assertEqual([entry["check"]["status"] for entry in state["history"]], ["unresolved", "verified"])
        self.assertIn("edge bound", state["history"][0]["check"]["detail"])
        self.assertEqual(state["history"][0]["response"]["request_id"], first["request_id"])
        self.assertEqual(set(state["history"][1]["check"]["evidence_sha256"]), set(self.settings["evidence_files"]))
        self.assertEqual(state["config"]["model"][-1], str(self.mailbox))
        self.assertEqual(json.loads(self.config.read_bytes()), self.settings)

    def test_same_id_rejects_changed_evidence_and_conflicting_answers(self):
        from integrations import mailbox
        path = self.project / "packet.json"
        original = {"request_id": "a", "remaining": 3, "evidence": [1]}
        mailbox.publish(path, original, refresh_budget=True)
        for packet, is_request in (({**original, "evidence": [True], "remaining": 2}, True),
                                   ({**original, "remaining": 2}, False)):
            with self.assertRaisesRegex(ValueError, "conflicting packet"):
                mailbox.publish(path, packet, refresh_budget=is_request)
        self.assertEqual(json.loads(path.read_bytes()), original)

    def test_existing_model_transport_fails_before_publication(self):
        for name in ("model", "prompt_model"):
            with self.subTest(name=name):
                self.config.write_text(json.dumps({**self.settings, name: [sys.executable, "unused.py"]}))
                result = subprocess.run(self.start, cwd=self.project, text=True, capture_output=True, timeout=10)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("already chooses a model transport", result.stderr)
                self.assertFalse((self.run / "state.json").exists())
                self.assertFalse(self.mailbox.exists())


if __name__ == "__main__":
    unittest.main()
