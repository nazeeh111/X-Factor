"""Drive a project-relative checker through the public file-mailbox interface."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import xfactor
from integrations import mailbox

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
                      "--involvement", "autonomous"]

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
        halted = subprocess.run(self.start, cwd=self.project, capture_output=True, timeout=120)
        self.assertNotEqual(halted.returncode, 0)
        self.assertIn(b"--command-timeout", halted.stderr)
        first_path, = self.mailbox.glob("*.request.json")
        first = json.loads(first_path.read_bytes())
        state = json.loads((self.run / "state.json").read_bytes())
        self.assertEqual(state["pending"]["request_id"], first["request_id"])
        self.assertFalse(state["history"])
        subprocess.run([sys.executable, str(ENGINE / "xfactor.py"), "extend", self.run, "1"],
                       cwd=self.project, capture_output=True, check=True)
        if preanswered:
            self.answer(first, 8, ["S", "A", "T"], [0, 2, 3, 8])

        # Follow the recovery hint. Do not race two real interpreter launches against the
        # intentionally short deadline that forced the disconnection above.
        retry = [str(ENGINE / "research"), "--resume", str(self.run), "--command-timeout", "60"]
        with subprocess.Popen(retry, cwd=self.project,
                              text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as running:
            deadline = time.monotonic() + 120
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
            stdout, stderr = running.communicate(timeout=120)
        self.assertEqual(running.returncode, 0, stderr)
        self.assertEqual(json.loads(first_path.read_bytes()), {**first, "remaining": first["remaining"] + 1})
        self.assertEqual(json.loads(stdout)["status"], "verified")
        state = json.loads((self.run / "state.json").read_bytes())
        self.assertEqual([entry["check"]["status"] for entry in state["history"]], ["unresolved", "verified"])
        self.assertIn("edge bound", state["history"][0]["check"]["detail"])
        self.assertEqual(state["history"][0]["response"]["request_id"], first["request_id"])
        self.assertEqual(set(state["history"][1]["check"]["evidence_sha256"]), set(self.settings["evidence_files"]))
        self.assertEqual(state["config"]["model"][-1], str(self.mailbox))
        self.assertEqual(state["config"]["timeout"], 60)
        self.assertEqual(json.loads(self.config.read_bytes()), self.settings)

    def test_same_id_rejects_changed_evidence_and_conflicting_answers(self):
        path = self.project / "packet.json"
        original = {"request_id": "a", "remaining": 3, "evidence": [1]}
        mailbox.publish(path, original, refresh_budget=True)
        for packet, is_request in (({**original, "evidence": [True], "remaining": 2}, True),
                                   ({**original, "remaining": 2}, False)):
            with self.assertRaisesRegex(ValueError, "conflicting packet"):
                mailbox.publish(path, packet, refresh_budget=is_request)
        self.assertEqual(json.loads(path.read_bytes()), original)

    def test_builtin_requires_exact_command_and_preserves_rejected_output(self):
        self.mailbox.mkdir()
        request = dict(request_id="r7", remaining=2, objective="A measured value")
        base = self.mailbox/mailbox.key("r7")
        request_file = base.with_suffix(".request.json")
        answer = base.with_suffix(".answer.json")
        model = [sys.executable,str(ENGINE/"integrations/mailbox.py"),"request",str(self.mailbox)]
        state = dict(config=dict(model=model,timeout=1),cwd=str(self.project))
        with patch.object(xfactor.adapter_io,"exchange",side_effect=AssertionError("child process")):
            reply = dict(request_id="r7",strategy="measure",claim="6")
            answer.write_text(json.dumps(reply))
            self.assertEqual(xfactor.invoke(state,"model",request),reply)
            self.assertEqual(json.loads(request_file.read_bytes()),request)
            self.assertEqual(xfactor.invoke(state,"model",dict(request,remaining=4)),reply)
            self.assertEqual(json.loads(request_file.read_bytes())["remaining"],4)
            with self.assertRaisesRegex(ValueError,"conflicting"):
                xfactor.invoke(state,"model",dict(request,objective="Another question"))
            for bad in (b"{",json.dumps(dict(reply,request_id="r8")).encode(),b"x"*(xfactor.LIMIT+102)):
                answer.write_bytes(bad)
                with self.assertRaises(xfactor.RejectedModelOutput) as raised:
                    xfactor.invoke(state,"model",request)
                self.assertEqual(raised.exception.data,bad[:xfactor.LIMIT])
                self.assertEqual(raised.exception.size,len(bad))
            with self.assertRaisesRegex(AssertionError,"child process"):
                xfactor.invoke(state,"model",request,model+["a nonstandard argument"])
            with self.assertRaisesRegex(AssertionError,"child process"):
                xfactor.invoke(state,"model",request,[*model[:3],"relative"])
            with self.assertRaisesRegex(AssertionError,"child process"):
                xfactor.invoke(state,"verifier",request,model)

    def test_timeout_leaves_one_request_open_and_a_retry_can_use_the_answer(self):
        msg=dict(request_id="r1",remaining=7)
        with self.assertRaises(subprocess.TimeoutExpired):
            mailbox.request(self.mailbox,msg,timeout=.02)
        req, = self.mailbox.glob("*.request.json")
        before=req.stat()
        self.assertEqual(json.loads(req.read_bytes()),msg)
        reply=dict(request_id="r1",claim="Test",strategy="Verify")
        mailbox.publish(self.mailbox/(mailbox.key("r1")+".answer.json"),reply)
        data,size=mailbox.request(self.mailbox,msg,timeout=2)
        self.assertEqual(size,len(data))
        self.assertEqual(json.loads(data),reply)
        self.assertEqual(before.st_ino,req.stat().st_ino)
        self.assertEqual(before.st_mtime_ns,req.stat().st_mtime_ns)

    def test_cancel_while_waiting_returns_without_consuming_a_reply(self):
        self.config.write_text(json.dumps(dict(self.settings, timeout=60)))
        with subprocess.Popen(self.start,cwd=self.project,text=True,stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE) as process:
            end=time.monotonic()+20
            while time.monotonic()<end and process.poll() is None:
                if list(self.mailbox.glob("*.request.json")):
                    break
                time.sleep(.03)
            try:
                request,=self.mailbox.glob("*.request.json")
                old=request.read_bytes()
                reply=subprocess.run([str(ENGINE/"research"),"--cancel",str(self.run)],
                                     text=True,capture_output=True,check=True,timeout=15)
                self.assertIn(json.loads(reply.stdout)["status"],("cancelled","cancellation_requested"))
                stdout,stderr=process.communicate(timeout=5)
                self.assertEqual(process.returncode,0,stderr)
                self.assertEqual(json.loads(stdout)["status"],"cancelled")
                self.assertEqual(json.loads((self.run/"state.json").read_bytes())["history"],[])
                self.assertEqual(request.read_bytes(),old)
                pending = subprocess.check_output([sys.executable,mailbox.__file__,"pending",self.mailbox])
                self.assertEqual(pending, b"")
                late = subprocess.run([sys.executable,mailbox.__file__,"answer",self.mailbox],
                                      input=old,capture_output=True)
                self.assertNotEqual(late.returncode,0)
                self.assertIn(b"cancelled",late.stderr)
                self.assertEqual(list(self.mailbox.glob("*.answer.json")),[])
            finally:
                if process.poll() is None:
                    process.kill()
                    process.communicate()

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
