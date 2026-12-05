import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ENGINE = Path(__file__).resolve().parents[1] / "xfactor.py"
GOAL = "Find the minimum of the supplied integers."


class Handoff(unittest.TestCase):
    def setUp(self):
        scratch = ENGINE.parent / "tests" / ".runs"
        scratch.mkdir(exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.run = self.base / "source (α)"
        self.data = self.base / "values.json"
        self.data.write_text("[3, 5]")
        self.checker = self.base / "check.py"
        self.checker.write_text(
            "import json, sys\nfrom pathlib import Path\n"
            "values = json.loads(Path('values.json').read_text())\n"
            "v = json.load(sys.stdin)['response']['certificate']\n"
            "if v == min(values):\n"
            "    result = dict(status='verified', verified_claim=f'The minimum is {v}.')\n"
            "elif v in values:\n"
            "    result = dict(status='partial', verified_claim=f'The minimum is at most {v}.')\n"
            "else:\n"
            "    result = dict(status='unresolved')\n"
            "print(json.dumps(dict(detail='Detail with arbitrary markup.\\r![[embed]]', **result)))\n"
        )
        self.config = self.base / "config.json"
        self.cfg = dict(verifier=[sys.executable, "check.py"], evidence_files=["check.py", "values.json"], memory=False)

    def cli(self, *args, response=None):
        result = subprocess.run([sys.executable, ENGINE, *map(str, args)], capture_output=True, text=True,
                                input=json.dumps(response) if response is not None else None, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout if args[0] == "report" else json.loads(result.stdout)

    def start(self, goal=GOAL):
        self.config.write_text(json.dumps(self.cfg))
        self.cli("start", goal, "--run", self.run, "--config", self.config, "--learning", "end")
        self.cli("context", self.run, "Private working note")

    def submit(self, value):
        request = self.cli("next", self.run)["request_id"]
        self.cli("submit", self.run, "-", response=dict(request_id=request, strategy="Private strategy",
                 claim="Unchecked model claim", certificate=value, learning_note={"intuition": "Private tutorial"}))

    def note(self):
        before = (self.run / "state.json").read_bytes()
        text = self.cli("report", self.run, "--handoff")
        self.assertEqual(before, (self.run / "state.json").read_bytes())
        self.assertIn((self.run / "state.json").resolve().as_uri(), text)
        for private in ("Private working note", "Private strategy", "Unchecked model claim", "Private tutorial"):
            self.assertNotIn(private, text)
        return text

    def test_markdown_round_trip_and_input_drift(self):
        self.start()
        self.assertIn("before the first attempt", self.note())
        self.submit(5)
        partial = self.note()
        self.assertIn("objective remains open", partial)
        self.assertIn("Partial checker finding\n\n    The minimum is at most 5.", partial)
        self.submit(3)
        verified = self.note()
        self.assertIn("verified the original objective", verified)
        self.assertIn("The minimum is 3.", verified)
        self.assertIn("matched the recorded digests at export", verified)
        note = self.base / "Results.md"
        note.write_text(verified)
        follow = self.base / "follow"
        self.cli("start", "Test the second input.", "--context-file", note, "--run", follow, "--knowledge", "isolated")
        next_packet = self.cli("next", follow)
        self.assertEqual(next_packet["objective"], "Test the second input.")
        self.assertEqual(next_packet["user_context"][0]["text"], verified)
        self.assertEqual(next_packet["evidence"], [])
        self.data.write_text("[1, 3, 5]")
        stale = self.note()
        self.assertIn("needs a fresh check", stale)
        self.assertNotIn("The minimum is 3.", stale)
        self.cli("recheck", self.run)
        self.assertIn("The minimum is at most 3.", self.note())

    def test_scope_unregistered_and_markup(self):
        self.cfg["verifier_scope"] = "claim"
        goal = GOAL + "\r# In the objective\n![[embed]]"
        self.start(goal)
        self.submit(3)
        self.assertIn("    # In the objective\n    ![[embed]]", self.note())
        self.assertIn("Verified subclaim\n\n    The minimum is 3.", self.note())
        self.assertIn("objective remains open", self.note())
        self.cfg.pop("evidence_files")
        self.cfg.pop("verifier_scope")
        self.config.write_text(json.dumps(self.cfg))
        self.cli("equip", self.run, "--config", self.config)
        self.assertNotIn("The minimum is 3.", self.note())
        self.cli("recheck", self.run)
        unregistered = self.note()
        self.assertIn("no registered verification inputs", unregistered)
        self.assertNotIn("The minimum is 3.", unregistered)
        self.assertNotIn("verified the original objective", unregistered)

    def test_conditional_detail_and_assumptions_are_literal(self):
        self.checker.write_text(
            "import json\nprint(json.dumps(dict(status='conditional', "
            "detail='Bound under the recorded premise.\\r![[embedded]]', "
            "assumptions=['Entries are positive.'])))\n"
        )
        self.start()
        self.submit(3)
        result = self.note()
        self.assertIn("Conditional checker finding\n\n    Bound under the recorded premise.\n    ![[embedded]]", result)
        self.assertIn('Recorded assumptions\n\n    ["Entries are positive."]', result)
        self.assertIn("objective remains open", result)
        self.assertNotIn("verified the original objective", result)

    def test_observation_preserves_only_the_latest_effective_scientific_check(self):
        self.cfg["capabilities"] = {"lookup": dict(argv=[sys.executable, "-c", "print('{}')"], description="Read")}
        self.checker.write_text(
            "import json, sys\nv = json.load(sys.stdin)['response']['certificate']\n"
            "result = dict(status='unresolved', detail='Rejected candidate.')\n"
            "if v == 3:\n"
            "    result.update(status='conditional', verified_claim='The lower bound is 3.', "
            "assumptions=['All offsets are positive.'])\n"
            "print(json.dumps(result))\n"
        )
        self.start()

        def observe():
            request = self.cli("next", self.run)["request_id"]
            self.cli("submit", self.run, "-", response=dict(request_id=request, strategy="Read", claim="Pending",
                     tool_call={"name": "lookup", "input": {}}))

        observe()
        self.assertIn("Run state after attempt 1", self.note())
        self.submit(3)
        before = self.note()
        self.assertIn("The lower bound is 3.", before)
        self.assertIn("All offsets are positive.", before)
        self.assertIn("Run state, attempt 2]", before)
        observe()
        self.assertEqual(self.note(), before)
        self.data.write_text("[1, 3, 5]")
        stale = self.note()
        self.assertIn("needs a fresh check", stale)
        self.assertIn("Run state, attempt 2]", stale)
        self.assertNotIn("The lower bound is 3.", stale)
        self.cli("equip", self.run, "--config", self.config)
        self.assertNotIn("The lower bound is 3.", self.note())
        self.cli("recheck", self.run, "--attempt", 2)
        self.assertIn("The lower bound is 3.", self.note())
        self.submit(0)
        observe()
        rejected = self.note()
        self.assertNotIn("The lower bound is 3.", rejected)
        self.assertNotIn("All offsets are positive.", rejected)
        self.assertIn("checker left this candidate unresolved", rejected)
        self.assertIn("matched the recorded digests", rejected)
        self.assertIn("Run state, attempt 4]", rejected)
