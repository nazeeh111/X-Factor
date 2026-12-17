"""The optional continuation must round trip, including revoked evidence and typed values."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from integrations.continuation import changes, encode, expand

ROOT = Path(__file__).resolve().parents[1]


class Updates(unittest.TestCase):
    def setUp(self):
        self.before = dict(objective="measure " * 260, instructions="read", remaining=3, request_id="x-1",
                           previous=[dict(check=1), dict(check=2)], related=[dict(record="withdrawn")],
                           evidence=[True], earlier=[1], old_field="Do not carry this")
        self.after = dict(self.before, remaining=2, request_id="x-2", related=[],
                          previous=[dict(check=2), dict(check=3)], evidence=[1])
        del self.after["old_field"]

    def test_only_named_fields_are_kept(self):
        patch = changes(self.before, self.after)
        self.assertEqual(1, patch["retain_recent"])
        self.assertNotIn("related", patch["keep"])
        self.assertNotIn("evidence", patch["keep"])
        self.assertEqual(patch["update"]["related"], [])
        self.assertEqual(encode(expand(self.before, patch)), encode(self.after))
        # The stored packet may already omit the live leads.
        patch = changes(dict(self.before, related=[]), self.after)
        self.assertEqual(encode(expand(self.before, patch)), encode(self.after))
        self.assertNotIn("withdrawn", str(patch))

    def test_invalid_parent_or_changed_history_requires_full_recovery(self):
        patch = changes(self.before, self.after)
        for parent in (None, dict(self.before, request_id="x-17"),
                       dict(self.before, objective="Unrelated"),
                       dict(self.before, previous=[dict(check=True)])):
            with self.subTest(parent=parent), self.assertRaises(ValueError):
                expand(parent, patch)
        for change in (dict(retain_recent=-1), dict(retain_recent=True), dict(keep=["related"]),
                       dict(keep={}), dict(update=[["status", "verified"]]), dict(update={"status":"verified"}), dict(sha256="0"*64)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                expand(self.before, dict(patch, **change))

    def test_corrected_history_replaces_prior_claims(self):
        updated = copy.deepcopy(self.after)
        updated["previous"][0] = dict(check="unresolved")
        patch = changes(self.before, updated)
        self.assertEqual(0, patch["retain_recent"])
        self.assertEqual(updated, expand(self.before, patch))
        for current in (dict(updated, recheck_candidate={}), dict(updated, remaining=8),
                        dict(updated, objective="Changed"), {"status":"cancelled"}):
            self.assertIs(current, changes(self.before, current))
            self.assertIs(current, expand(None, current))

    def test_live_decision_and_scoped_data_are_never_inherited(self):
        scoped = {"operator_decision": {"selection": "proceed"}, "user_context": ["old note"],
                  "prior_recheck": {"source": "old source"}, "predecessor_finding": "old",
                  "checked_progress": ["one claim"], "verifier_scope": "claim"}
        before = dict(self.before, **scoped)
        for current in (self.after, dict(self.after, **scoped), dict(self.after, user_context=["updated"])):
            patch = changes(before, current)
            self.assertFalse(set(scoped).intersection(patch["keep"]))
            self.assertEqual(current, expand(before, patch))

    def test_invalidated_request_reloads_the_latest_note(self):
        with tempfile.TemporaryDirectory() as home:
            def run(*args, reply=None, ok=True):
                cmd = [sys.executable, "-B", "-S", ROOT / "xfactor.py", *args]
                status = subprocess.run(cmd, input=json.dumps(reply), cwd=home, capture_output=True,
                                        text=True, timeout=120)
                self.assertEqual(ok, status.returncode == 0, status.stderr)
                return json.loads(status.stdout) if ok else status.stderr

            initial = json.loads(subprocess.check_output([sys.executable, "-B", "-S", ROOT / "research",
                                 "--native", "--run", "experiment", "--knowledge", "isolated",
                                 "--steps", "3", "Recover the spectrum. " * 120], cwd=home, timeout=120))
            reply = dict(request_id=initial["request_id"], strategy="Compute the spectrum.",
                         claim="The spectrum may be flat.", certificate=[1],
                         research_check={"local_calculation": "Fourier transform of supplied samples."})
            run("context", "experiment", "Use millihertz in the table.")
            error = run("submit", "experiment", "-", "--changes", reply=reply, ok=False)
            self.assertIn("refreshed request", error)
            latest = run("next", "experiment")
            self.assertNotEqual(initial["request_id"], latest["request_id"])
            reply["request_id"] = latest["request_id"]
            message = run("submit", "experiment", "-", "--changes", reply=reply)
            with self.assertRaises(ValueError):
                expand(initial, message)
            restored = expand(latest, message)
            self.assertEqual(restored, run("next", "experiment"))
            self.assertIn("millihertz", str(restored["user_context"]))

    def test_a_short_return_does_not_pay_for_an_envelope(self):
        tiny = dict(remaining=2, request_id="1")
        next_tiny = dict(remaining=1, request_id="2")
        self.assertIs(changes(tiny, next_tiny), next_tiny)

    def test_native_packets_after_submission_interruption_and_retry(self):
        with tempfile.TemporaryDirectory() as home:
            folder = Path(home).resolve()

            def cli(*args, payload=None):
                output = subprocess.check_output([sys.executable, "-B", "-S", ROOT / "xfactor.py", *args],
                                                 input=json.dumps(payload).encode(), cwd=folder, timeout=120)
                return json.loads(output)

            cfg = folder/"config.json"
            cfg.write_text(json.dumps({"live_research":True, "memory":False}))
            cli_start = [sys.executable, "-B", "-S", ROOT/"research", "--native", "--config", cfg,
                         "--run", "case", "--steps", "7", "Find the scoped polynomial identity. " * 40]
            full = json.loads(subprocess.check_output(cli_start, cwd=folder, timeout=120))
            for i in range(7):
                answer = dict(request_id=full["request_id"], claim="Check identity on the selected grid.",
                              strategy="Change one grid parameter.", certificate=i)
                if i == 0:
                    answer["research_check"] = {"local_calculation": "Pure arithmetic on the finite grid."}
                part = cli("submit", "case", "-", "--changes", payload=answer)
                restored = expand(full, part)
                reopened = cli("next", "case")
                self.assertEqual(encode(reopened), encode(restored))
                if i == 6:
                    self.assertEqual(part["status"], "exhausted")
                else:
                    self.assertEqual(part["after"], full["request_id"])
                    self.assertLess(len(encode(part)), len(encode(reopened)))
                    if i == 4:
                        self.assertEqual(part["retain_recent"], 3)
                    if i == 1:
                        # A lost reply must allow recovery from the ledger alone.
                        retry = cli("submit", "case", "-", "--changes", payload=answer)
                        self.assertEqual(encode(reopened), encode(retry))
                full = restored
            state = json.loads((folder / "case/state.json").read_bytes())
            self.assertEqual(len(state["history"]), 7)
            self.assertNotIn("retain_recent", state)


if __name__ == "__main__":
    unittest.main()
