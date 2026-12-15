import concurrent.futures
import hashlib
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
ENGINE = ROOT / "xfactor.py"
GOAL = "Determine the exact minimum under the stated assumptions."


class ResearcherContext(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()
        self.run = self.base / "run"
        self.config = self.base / "config.json"
        self.note = self.base / "note.txt"
        self.state = self.run / "state.json"

    def cli(self, *args, data=None, ok=True):
        result = subprocess.run([sys.executable, ENGINE, *map(str, args)], cwd=ROOT,
                                input=json.dumps(data) if data is not None else None,
                                text=True, capture_output=True, timeout=120)
        if not ok:
            self.assertNotEqual(result.returncode, 0)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def start(self, *args, **config):
        self.config.write_text(json.dumps(config))
        return self.cli("start", GOAL, "--config", self.config, "--run", self.run, *args)

    def test_native_snapshot_refresh_and_concurrent_replay(self):
        original = "Failed reduction\r\nSee lemma α.\r\n"
        self.note.write_bytes(original.encode())
        self.start("--context-file", self.note)
        first = self.cli("next", self.run)
        self.note.unlink()
        self.assertEqual(first["user_context"], [{"text": original, "after_attempt": 0}])
        self.assertEqual(first["objective"], GOAL)
        self.assertEqual(first["evidence"], [])
        with concurrent.futures.ThreadPoolExecutor() as pool:
            receipts = list(pool.map(lambda _: self.cli("context", self.run, "Focus on the odd case."), range(4)))
        self.assertEqual(sum(r["added"] for r in receipts), 1)
        self.assertEqual(len({r["id"] for r in receipts}), 1)
        reply = dict(request_id=first["request_id"], strategy="Old plan", claim="Unchecked.")
        self.assertIn("refreshed", self.cli("submit", self.run, "-", data=reply, ok=False))
        fresh = self.cli("drive", self.run)
        self.assertNotEqual(fresh["request_id"], first["request_id"])
        self.assertEqual(fresh["user_context"][1]["text"], "Focus on the odd case.")
        self.assertEqual(self.cli("next", self.run), fresh)
        self.assertFalse(self.cli("context", self.run, original)["added"])
        self.assertEqual(self.cli("next", self.run), fresh)

    def test_checkpoint_is_recovered_with_original_request_and_delivery_receipt(self):
        # A child that killed the engine after its effect leaves a real durable intent.
        tool = self.base / "tool.py"
        tool.write_text("""import os, signal
from pathlib import Path
with Path('calls').open('a') as out:
    print(os.environ['X_FACTOR_OPERATION_ID'], file=out)
os.kill(int(os.environ["X_FACTOR_TEST_DRIVER_PID"]), signal.SIGKILL)
""")
        self.start(capabilities={"act": {"argv": [sys.executable, str(tool)],
                   "description": "fixture", "delivery": "at_most_once"}})
        first = self.cli("next", self.run)
        reply = dict(request_id=first["request_id"], strategy="Measure", claim="Unchecked.",
                     tool_call=dict(name="act", input={}))
        driver = """
import os, xfactor
os.environ["X_FACTOR_TEST_DRIVER_PID"] = str(os.getpid())
xfactor.main()
"""
        interrupted = subprocess.run([sys.executable, "-c", driver, "submit", self.run, "-"],
                                     cwd=ROOT, input=json.dumps(reply), text=True,
                                     capture_output=True, timeout=120)
        self.assertEqual(interrupted.returncode, -signal.SIGKILL)
        checkpoint = self.run / "response.json"
        saved = checkpoint.read_bytes()
        receipt = self.cli("context", self.run, "Try the smaller input next.")
        self.assertTrue(receipt["checkpoint_pending"])
        self.assertEqual(checkpoint.read_bytes(), saved)
        self.assertEqual(self.cli("next", self.run)["request_id"], first["request_id"])
        new = self.cli("drive", self.run)
        self.assertTrue(new["previous"][0]["check"]["needs_reconciliation"])
        self.assertTrue(new["previous"][0]["later_researcher_context"])
        self.assertEqual(new["user_context"][0]["text"], "Try the smaller input next.")
        self.assertEqual(len((self.base / "calls").read_text().splitlines()), 1)
        self.assertFalse(checkpoint.exists())

    def test_initial_notes_reach_model_before_established_or_peer_fast_path(self):
        self.note.write_text("My failed attempt restricts the triple to nonnegative integers.")
        goal = "Sum of three cubes for 42"
        packet = self.cli_frontdoor(goal, "--context-file", self.note)
        self.assertEqual(packet["objective"], goal)
        self.assertEqual(packet["user_context"][0]["text"], self.note.read_text())
        self.assertEqual(json.loads(self.state.read_bytes())["history"], [])

        config = dict(verifier=[sys.executable, "-c", "print('{\"status\":\"verified\",\"detail\":\"fixture\"}')"],
                      reuse_verified=True)
        self.run = self.base / "peer"
        self.start(**config)
        prior = self.cli("next", self.run)
        self.cli("submit", self.run, "-", data=dict(request_id=prior["request_id"], strategy="A", claim="B", certificate=[1]))
        self.run = self.base / "with-note"
        self.start("--context-file", self.note, **config)
        packet = self.cli("drive", self.run)
        self.assertIn("request_id", packet)
        self.assertEqual(packet["user_context"][0]["text"], self.note.read_text())
        self.assertNotIn("preflight", json.loads((self.run / "state.json").read_text()))

    def cli_frontdoor(self, objective, *flags):
        proc = subprocess.run([sys.executable, ROOT / "research", objective, "--native", "--run", self.run,
                               "--involvement", "autonomous", *flags],
                              cwd=self.base, capture_output=True, text=True, timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def test_pending_decision_and_terminal_budget_survive_context(self):
        self.start("--steps", 2, "--involvement", "consult")
        packet = self.cli("next", self.run)
        choices = [{"id": x, "label": x.title()} for x in ["odd", "even"]]
        handoff = self.cli("submit", self.run, "-", data=dict(request_id=packet["request_id"],
                           strategy="Partition", claim="Unchecked", decision=dict(question="Which case?", choices=choices)))
        self.assertEqual(self.cli("context", self.run, "Test parity.")["status"], "awaiting_decision")
        self.assertEqual(self.cli("next", self.run)["decision"], handoff["decision"])
        packet = self.cli("drive", self.run, "--decide", handoff["decision"]["id"], "odd")
        self.assertEqual(packet["operator_decision"]["choice"]["id"], "odd")
        self.assertEqual(packet["user_context"][0]["after_attempt"], 1)
        self.cli("submit", self.run, "-", data=dict(request_id=packet["request_id"], strategy="Odd", claim="Open"))
        late = self.cli("context", self.run, "New note")
        self.assertTrue(late["added"])
        self.assertEqual(late["status"], "exhausted")
        saved = self.state.read_bytes()
        self.assertFalse(self.cli("context", self.run, "Test parity.")["added"])
        self.assertEqual(self.state.read_bytes(), saved)

    def test_note_character_rules_match_every_unicode_control(self):
        import unicodedata
        from integrations import user_context
        controls = {chr(n) for n in range(sys.maxunicode+1) if unicodedata.category(chr(n))=="Cc"}
        allowed = set("\r\n\t")
        self.assertEqual(set(user_context.CONTROL.findall("".join(map(chr, range(sys.maxunicode+1))))),
                         controls - allowed)
        for c in controls - allowed:
            with self.assertRaises(ValueError):
                user_context.validate("result " + c)
        for text in ("", "  ", "\n\r\t", "\u2002\u3000"):
            with self.assertRaises(ValueError):
                user_context.validate(text)
        text = "18 µm\r\nβ\t→ measured\u0301"
        self.assertEqual(user_context.validate(text), text.encode())

    def test_invalid_and_oversized_input_never_changes_state(self):
        self.note.write_bytes(b"\xff")
        self.assertTrue(self.cli("start", GOAL, "--run", self.run, "--context-file", self.note, ok=False))
        self.assertFalse(self.state.exists())
        self.start()
        saved = self.state.read_bytes()
        for raw in [b"\xff", b"  \r\n", b"text\0", b"x" * (256 * 1024 + 1)]:
            self.note.write_bytes(raw)
            self.cli("context", self.run, "--file", self.note, ok=False)
        fifo = self.base / "fifo"
        os.mkfifo(fifo)
        self.cli("context", self.run, "--file", fifo, ok=False)
        self.cli("context", self.run, "some text", "--file", self.note, ok=False)
        self.assertEqual(self.state.read_bytes(), saved)
        for letter in ["a", "b", "c", "d"]:
            self.note.write_text(letter * (256 * 1024))
            self.cli("context", self.run, "--file", self.note)
        saved = self.state.read_bytes()
        self.cli("context", self.run, "c", ok=False)
        self.assertEqual(self.state.read_bytes(), saved)

    def test_large_handoff_survives_source_edit_and_pages_through_native_and_command_hosts(self):
        note = "🌱 Équation λ.\r\n" * 2800 + "Dernier résultat 試験 🌱\r\n"
        self.assertGreater(len(note.encode()), 32 * 1024)
        self.note.write_bytes(note.encode())
        self.start("--steps", 20, capabilities={"read_observation": {
            "argv": [sys.executable, "-c", "raise SystemExit(1)"], "description": "Name collision"}})
        empty = self.cli("next", self.run)
        receipt = self.cli("context", self.run, "--file", self.note)
        self.assertFalse(self.cli("context", self.run, "--file", self.note)["added"])
        self.note.write_text("Replacement contents")
        packet = self.cli("next", self.run)
        self.assertNotEqual(packet["request_id"], empty["request_id"])
        self.assertEqual(self.cli("drive", self.run)["request_id"], packet["request_id"])
        preview, = packet["user_context"]
        self.assertNotIn("text", preview)
        self.assertTrue(note.startswith(preview["preview"]))
        self.assertEqual(preview["sha256"], hashlib.sha256(note.encode()).hexdigest())
        self.assertEqual(preview["sha256"], receipt["id"])
        self.assertEqual(preview["context_note"], 1)
        self.assertEqual(packet["context_reader"], "read_observation_2")
        self.assertLess(len(json.dumps(packet).encode()), 8000)
        parts = []
        for n in range(1, preview["pages"] + 1):
            reply = dict(request_id=packet["request_id"], strategy="Read the handoff", claim="Unverified notes",
                         tool_call=dict(name=packet["context_reader"], input=dict(context_note=1, page=n)))
            check = self.cli("submit", self.run, "-", data=reply)
            self.assertTrue(check["researcher_context"])
            self.assertEqual(check["status"], "unresolved")
            parts.append(check["observation"]["text"])
            packet = self.cli("next", self.run)
            self.assertEqual(packet["previous"][-1]["check"]["observation"], check["observation"])
            self.assertLess(len(json.dumps(packet).encode()), 35000)
            self.assertFalse(any("observation" in old["check"] for old in packet["previous"][:-1]))
        self.assertEqual("".join(parts).encode(), note.encode())

        # A standalone prompt command sees the same reader and can jump to the tail.
        model = self.base / "reader.py"
        model.write_text("""import json, sys
from pathlib import Path
packet = json.loads(sys.stdin.read().split('\\n\\n', 1)[1])
response = dict(strategy='Read the last page', claim='Researcher context')
if not packet['previous']:
    note, = packet['user_context']
    response['tool_call'] = dict(name=packet['context_reader'],
        input=dict(context_note=note['context_note'], page=note['pages']))
else:
    item = packet['previous'][-1]['check']['observation']
    Path('last-page').write_bytes(item['text'].encode())
print(json.dumps(response))
""")
        self.run = self.base / "command"
        self.note.write_bytes(note.encode())
        self.start("--steps", 2, "--context-file", self.note, prompt_model=[sys.executable, str(model)])
        self.note.unlink()
        self.assertEqual(self.cli("drive", self.run)["completed"], 2)
        self.assertEqual((self.base / "last-page").read_bytes(), parts[-1].encode())

    def test_context_while_command_model_runs_supersedes_unexecuted_action(self):
        model = self.base / "model.py"
        model.write_text("""import json, sys, time
from pathlib import Path
packet = json.load(sys.stdin)
with Path('requests').open('a') as out:
    print(json.dumps(packet), file=out)
if not packet.get('user_context'):
    Path('working').touch()
    for _ in range(500):
        if Path('release').exists():
            break
        time.sleep(.02)
    else:
        raise RuntimeError('did not release command')
    action = {'tool_call': {'name': 'act', 'input': {}}}
else:
    action = {}
print(json.dumps(dict(request_id=packet['request_id'], strategy='Report', claim='Open', **action)))
""")
        self.start("--steps", 1, model=[sys.executable, str(model)], capabilities={
            "act": dict(argv=[sys.executable, "-c", "open('effect', 'w').close()"], description="fixture")})
        proc = subprocess.Popen([sys.executable, ENGINE, "drive", self.run], cwd=ROOT,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            deadline = time.monotonic() + 60
            while not (self.base / "working").exists() and time.monotonic() < deadline:
                time.sleep(.02)
            self.assertTrue((self.base / "working").exists())
            self.assertTrue(self.cli("context", self.run, "This case was already measured.")["added"])
            (self.base / "release").touch()
            stdout, stderr = proc.communicate(timeout=120)
            self.assertEqual(proc.returncode, 0, stderr)
            summary = json.loads(stdout)
            self.assertEqual((summary["status"], summary["completed"]), ("exhausted", 1))
            self.assertTrue(summary["latest"]["superseded"])
            self.assertEqual(len((self.base / "requests").read_text().splitlines()), 1)
            subprocess.run(summary["extend_argv"], capture_output=True, check=True)
            self.assertEqual(self.cli("drive", self.run)["completed"], 2)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()
        first, second = map(json.loads, (self.base / "requests").read_text().splitlines())
        self.assertNotEqual(first["request_id"], second["request_id"])
        self.assertEqual(second["user_context"][0]["text"], "This case was already measured.")
        self.assertFalse((self.base / "effect").exists())
