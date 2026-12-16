import json
from pathlib import Path
import signal
import sqlite3
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "xfactor.py"
CRASH_DRIVER = [sys.executable, "-c", """
import os, xfactor
os.environ["X_FACTOR_TEST_DRIVER_PID"] = str(os.getpid())
xfactor.main()
"""]


class RequestReplay(unittest.TestCase):
    def setUp(self):
        fixture = tempfile.TemporaryDirectory()
        self.addCleanup(fixture.cleanup)
        self.base = Path(fixture.name).resolve()
        self.run = self.base / "run"
        self.config = self.base / "config.json"
        self.state = self.run / "state.json"
        self.checkpoint = self.run / "response.json"
        self.evidence = self.base / "evidence.txt"
        self.evidence.write_text("sample")
        self.config.write_text(json.dumps({
            "verifier": [sys.executable, "check.py"], "verifier_scope": "claim",
            "evidence_files": [self.evidence.name],
        }))
        (self.base / "check.py").write_text('''import json, sys
from pathlib import Path
packet = json.load(sys.stdin)
if Path("busy").exists():
    raise SystemExit(75)
value = packet["response"]["certificate"]["data"][0]
assert type(value) is int
with Path("checks").open("a") as checks:
    print(value, file=checks)
print(json.dumps({"status":"verified","detail":f"checked integer {value}"}))
''')

    def invoke(self, *args, reply=None, engine=None, success=True):
        command = [sys.executable, ENGINE] if engine is None else engine
        proc = subprocess.run([*command, *map(str, args)], cwd=ROOT,
                              input=None if reply is None else json.dumps(reply),
                              text=True, capture_output=True, timeout=120)
        if success:
            self.assertEqual(proc.returncode, 0, proc.stderr)
            return json.loads(proc.stdout)
        self.assertNotEqual(proc.returncode, 0)
        return proc

    def start(self):
        self.invoke("start", "Check a local sample", "--run", self.run,
                    "--steps", 12, "--config", self.config)

    def next_reply(self, **fields):
        packet = self.invoke("next", self.run)
        return dict(request_id=packet["request_id"], claim="Local sample",
                    strategy="Check the sample", **fields)

    def submit(self, reply, **kwargs):
        return self.invoke("submit", self.run, "-", reply=reply, **kwargs)

    def test_pending_and_committed_comparison_preserves_nested_types(self):
        self.start()
        first = self.next_reply(certificate={"data": [1], "label": "x"}, learning_note={"round": 1})
        busy = self.base / "busy"
        busy.touch()
        self.submit(first, success=False)
        self.assertNotIn("learning_note", json.loads(self.checkpoint.read_bytes()))
        # A pre-upgrade checkpoint can contain the original private annotation.
        # Matching it still requires identical types until the first commit.
        self.checkpoint.write_text(json.dumps(first))
        state_before = self.state.read_bytes()
        checkpoint_before = self.checkpoint.read_bytes()
        busy.unlink()
        reordered = dict(reversed(first.items()), certificate={"label": "x", "data": [1]})
        for alternative in [
            dict(first, certificate={"data": [True], "label": "x"}),
            dict(first, certificate={"data": [1.0], "label": "x"}),
            dict(first, learning_note={"round": True}),
        ]:
            self.assertIn("differs from checkpoint", self.submit(alternative, success=False).stderr)
            self.assertEqual((self.state.read_bytes(), self.checkpoint.read_bytes()),
                             (state_before, checkpoint_before))
        verified = self.submit(reordered)
        self.assertEqual(verified["status"], "verified")
        self.assertEqual(self.submit(dict(reordered, learning_note="changed")), verified)
        for value in (True, 1.0):
            conflict = dict(first, certificate={"data": [value], "label": "x"})
            self.assertIn("differs from the committed", self.submit(conflict, success=False).stderr)
            self.checkpoint.write_text(json.dumps(conflict))
            self.invoke("status", self.run)
            self.assertTrue(self.checkpoint.exists())
        self.checkpoint.write_text(json.dumps(first))
        self.invoke("status", self.run)
        self.assertFalse(self.checkpoint.exists())
        self.assertEqual((self.base / "checks").read_text().splitlines(), ["1"])

    def test_fresh_retries_preserve_science_without_archiving_retired_extras(self):
        self.start()
        first = self.next_reply(certificate={"data": [2]}, learning_note={"answer": "obsolete reply"})
        busy = self.base / "busy"
        busy.touch()
        self.submit(first, success=False)
        self.assertNotIn("obsolete reply", self.checkpoint.read_text())
        self.assertIn("differs from checkpoint", self.submit(
            dict(first, certificate={"data": [2.0]}), success=False).stderr)
        busy.unlink()
        result = self.submit(first)
        self.assertEqual(result["status"], "verified")
        self.assertNotIn("obsolete reply", self.state.read_text())
        self.assertEqual(self.submit(dict(first, learning_note={"answer": "ignored"})), result)
        self.assertEqual((self.base / "checks").read_text().splitlines(), ["2"])

    def test_historical_receipt_uses_its_own_recheck_and_preserves_pending(self):
        self.start()
        first = self.next_reply(certificate={"data": [1]})
        self.submit(first)
        self.evidence.write_text("replacement")
        self.assertTrue(self.submit(first)["needs_recheck"])
        check = self.invoke("recheck", self.run)
        second = self.next_reply(certificate={"data": [2]})
        self.assertNotEqual(self.submit(second)["detail"], check["detail"])
        third = self.next_reply(certificate={"data": [3]})
        (self.base / "busy").touch()
        self.submit(third, success=False)
        unchanged = self.state.read_bytes(), self.checkpoint.read_bytes()
        self.assertEqual(self.submit(first), check)
        self.assertIn("differs from the committed", self.submit(dict(first, claim="other"), success=False).stderr)
        self.evidence.write_text("third version")
        self.assertTrue(self.submit(first)["needs_recheck"])
        self.assertEqual((self.state.read_bytes(), self.checkpoint.read_bytes()), unchanged)
        self.assertEqual((self.base / "checks").read_text().splitlines(), ["1", "1", "2"])

    def configure_tools(self):
        (self.base / "tool.py").write_text('''import json, os, signal, sqlite3, sys
from pathlib import Path
packet = json.load(sys.stdin)
assert set(packet) == {"objective", "input"}
op = os.environ["X_FACTOR_OPERATION_ID"]
kind = sys.argv[1]
db = sqlite3.connect("effects.sqlite")
if kind == "lookup":
    count, = db.execute("select count(*) from effects where op=?", (packet["input"]["operation_id"],)).fetchone()
    print(json.dumps({"count":count}))
else:
    with db:
        db.execute("insert into invocations values (?)", (op,))
        if kind != "cooperative" or not db.execute("select 1 from effects where op=?", (op,)).fetchone():
            db.execute("insert into effects values (?)", (op,))
    if Path("kill-parent").exists():
        Path("kill-parent").unlink()
        os.kill(int(os.environ["X_FACTOR_TEST_DRIVER_PID"]), signal.SIGKILL)
        sys.exit(0)
    if Path("fail").exists():
        sys.exit(1)
    print(json.dumps({"id":op,"value":packet["input"]}))
''')
        with sqlite3.connect(self.base / "effects.sqlite") as db:
            db.execute("create table invocations(op text)")
            db.execute("create table effects(op text)")
        def spec(kind, **options):
            return dict(argv=[sys.executable, "tool.py", kind], description="Local fixture", **options)
        guarded = spec("uncooperative", delivery="at_most_once")
        self.config.write_text(json.dumps({"capabilities": {
            "action": guarded, "another": guarded,
            "measure": spec("cooperative"), "lookup": spec("lookup"),
        }}))
        self.start()

    def calls(self):
        with sqlite3.connect(self.base / "effects.sqlite") as db:
            return [row[0] for row in db.execute("select op from invocations order by rowid")]

    def tool(self, name, query):
        return self.next_reply(tool_call={"name": name, "input": query})

    def test_interrupted_effect_is_reconciled_by_a_read_only_tool(self):
        self.configure_tools()
        executable = self.base / "local-python"
        executable.symlink_to(sys.executable)
        config = json.loads(self.config.read_bytes())
        config["capabilities"]["action"]["argv"][0] = str(executable)
        self.config.write_text(json.dumps(config))
        self.invoke("equip", self.run, "--config", self.config)
        first = self.tool("action", {"v": [1], "x": "tag"})
        (self.base / "kill-parent").touch()
        self.assertEqual(self.submit(first, engine=CRASH_DRIVER, success=False).returncode, -signal.SIGKILL)
        self.assertTrue(self.checkpoint.exists())
        self.assertFalse(json.loads(self.state.read_bytes())["history"])
        operation, = self.calls()
        executable.unlink()
        uncertain = self.submit(first)
        self.assertTrue(uncertain["needs_reconciliation"])
        self.assertEqual(uncertain["operation_id"], operation)
        self.assertNotIn("observation", uncertain)
        executable.symlink_to(sys.executable)
        again = self.tool("action", {"x": "tag", "v": [1]})
        self.assertEqual(self.submit(again), uncertain)
        looked_up = self.submit(self.tool("lookup", {"operation_id": operation}))
        self.assertEqual(looked_up["observation"], {"count": 1})
        self.assertEqual(self.calls(), [operation])

    def test_confirmed_effect_survives_loss_of_history_commit(self):
        self.configure_tools()
        query = {"v": 1, "tag": "sample"}
        first = self.tool("action", query)
        interrupted = '''import os, sys, xfactor
save = xfactor.save
def interrupt(path, obj, **kwargs):
    if path.name == "state.json" and obj["history"]:
        os._exit(47)
    save(path, obj, **kwargs)
xfactor.save = interrupt
xfactor.main()
'''
        self.assertEqual(self.submit(first, engine=[sys.executable, "-c", interrupted], success=False).returncode, 47)
        recovered = self.submit(first)
        op = recovered["operation_id"]
        self.assertEqual(recovered["observation"], {"id": op, "value": query})
        self.assertEqual(self.submit(self.tool("action", dict(reversed(query.items())))), recovered)
        self.assertEqual(self.calls(), [op])
        for name, value in (("another", 1), ("action", True), ("action", 1.0)):
            self.submit(self.tool(name, dict(query, v=value)))
        self.run = self.base / "second-run"
        self.start()
        self.submit(self.tool("action", query))
        self.assertEqual(len(set(self.calls())), 5)

    def test_default_adapter_can_use_stable_id_and_repeat_in_a_new_request(self):
        self.configure_tools()
        first = self.tool("measure", {"v": 1, "tag": "sample"})
        (self.base / "kill-parent").touch()
        self.assertEqual(self.submit(first, engine=CRASH_DRIVER, success=False).returncode, -signal.SIGKILL)
        recovered = self.submit(first)
        op = recovered["observation"]["id"]
        self.assertEqual(self.calls(), [op, op])
        check = self.submit(self.tool("lookup", {"operation_id": op}))
        self.assertEqual(check["observation"], {"count": 1})
        self.assertEqual(self.submit(first), recovered)
        deliberate = self.submit(self.tool("measure", first["tool_call"]["input"]))
        self.assertNotEqual(deliberate["observation"]["id"], op)
        self.assertEqual(len(self.calls()), 3)

    def test_nonzero_after_effect_also_requires_reconciliation(self):
        self.configure_tools()
        (self.base / "fail").touch()
        first = self.submit(self.tool("action", {}))
        self.assertTrue(first["needs_reconciliation"])
        (self.base / "fail").unlink()
        self.assertEqual(self.submit(self.tool("action", {})), first)
        self.assertEqual(self.calls(), [first["operation_id"]])

    def test_unreadable_or_inconsistent_receipt_preserves_the_delivery_fence(self):
        self.configure_tools()
        checked = self.submit(self.tool("action", {"sample": "local"}))
        op = checked["operation_id"]
        receipt = self.run / f"capability-{op}.json"
        for content in (b"", b"not JSON", b"{}", b"[]",
                        b'{"status":"returned","operation_id":"other","observation":{"ok":true}}'):
            receipt.write_bytes(content)
            result = self.submit(self.tool("action", {"sample": "local"}))
            self.assertTrue(result["needs_reconciliation"])
            self.assertEqual(result["operation_id"], op)
            self.assertEqual(receipt.read_bytes(), content)
        self.assertEqual(self.calls(), [op])


if __name__ == "__main__":
    unittest.main()
