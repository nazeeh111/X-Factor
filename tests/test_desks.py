"""Synthetic controllers, no test secrets or actual investigators needed."""
import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from evaluation.replication import desks, public


class Controller(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.plan = desks.matrix(exploratory=True)
        self.first = next(x for x in self.plan if x["arm"] == "native" and x["stage"] == 1)
        self.second = next(x for x in self.plan if x["previous"] == self.first["id"])
        self.inputs = self.root / "fixture"
        self.inputs.mkdir()
        for f in ("public.py", "participant.py", "runtime-pins.json"):
            shutil.copyfile(desks.HERE/f, self.inputs/f)
        hashes = {}
        for i, contents in enumerate((b"Disposable objective", b"Revised conditions"), 1):
            f = self.inputs / f"{self.first['task']}.{i}.txt"
            f.write_bytes(contents)
            hashes[f.name] = desks.digest(contents)
        (self.inputs / "freeze.json").write_text(json.dumps({"artifacts_sha256": hashes}))
        change = patch.object(desks, "HERE", self.inputs)
        change.start()
        self.addCleanup(change.stop)

    def test_order_and_sampling_cost(self):
        self.assertEqual(len(set(x["id"] for x in self.plan)), 66)
        self.assertEqual(sum(x["seconds"] for x in desks.matrix()), 11160)
        for task in desks.TASKS:
            orders = [[x["arm"] for x in desks.matrix()
                       if x["task"] == task and x["stage"] == 1 and x["repeat"] == n] for n in (1,2)]
            self.assertEqual(orders[0], list(reversed(orders[1])))

    def trial(self, *, invalid=None, changed=False):
        args = desks.stage(self.root, self.first, self.inputs)
        desk = args[0]
        (desk / "START").touch()
        answer = desk / "final.json"
        def act(_):
            if not answer.exists():
                answer.write_bytes(b'{"v":1}')
                return
            self.assertFalse((desk/"DONE").exists())
            if changed:
                (desk / "task.txt").write_text("different input")
            if invalid == "oversize":
                answer.write_bytes(b'{"v":0}' + b' ' * 32768)
            elif invalid == "replacement":
                answer.write_bytes(b'{"v":4}')
            elif invalid == "malformed":
                answer.write_bytes(b'{"v":')
            subprocess.run([sys.executable,"-I","-B","-S","participant.py","finish"],cwd=desk,check=True)
            # This last write must never be used.
            answer.write_bytes(b'{"v":2}')
        with patch.object(desks.time, "sleep", act), contextlib.redirect_stdout(io.StringIO()):
            receipt = desks.monitor(self.root, self.first, *args)
        self.assertEqual(receipt["stopped_by"],"participant")
        self.assertEqual(receipt["state"],"sealed")
        return receipt

    def test_correct_pair_and_late_write(self):
        receipt = self.trial()
        self.assertEqual(receipt["artifacts"]["final.json"],desks.digest(b'{"v":1}'))
        desk, _, _ = desks.stage(self.root,self.second,self.inputs)
        self.assertEqual((desk / "prior/final.json").read_bytes(),b'{"v":1}')
        self.assertEqual((desk / "change.txt").read_bytes(),b"Revised conditions")
        self.assertFalse((desk / "prior/events.jsonl").exists())
        self.assertFalse((desk / "prior/clock.json").exists())

    def test_valid_earlier_answer_displaced(self):
        receipt = self.trial(invalid="replacement")
        self.assertEqual(receipt["artifacts"]["final.json"],desks.digest(b'{"v":4}'))
        self.assertEqual(len(receipt["submissions"]), 2)

    def test_oversize_replacement_cannot_revive_prior(self):
        receipt = self.trial(invalid="oversize")
        self.assertNotIn("final.json",receipt["artifacts"])
        self.assertIsNone(receipt["submissions"][-1]["sha256"])
        desk, _, _ = desks.stage(self.root,self.second,self.inputs)
        self.assertFalse((desk/"prior/final.json").exists())

    def test_malformed_replacement_remains_the_endpoint(self):
        receipt = self.trial(invalid="malformed")
        self.assertEqual(receipt["artifacts"]["final.json"],desks.digest(b'{"v":'))

    def test_quarantine_reject_mismatch_and_retry_failed_preparation(self):
        with self.assertRaises(ValueError):
            desks.stage(self.root, self.second, self.inputs)
        self.assertFalse((self.root/"desks"/self.second["id"]).exists())
        record = self.trial(changed=True)
        self.assertEqual(record["changed"],["task.txt"])
        for updates in (dict(arm="auto"),dict(task="R03"),dict(repeat=2)):
            with self.assertRaises(ValueError):
                desks.handoff(self.root, self.root, dict(self.second, **updates))
        desk, _, handoff = desks.stage(self.root, self.second, self.inputs)
        self.assertIn("quarantined",handoff)
        self.assertFalse((desk / "prior").exists())

    def test_no_start_is_counted_and_desk_cannot_be_reused(self):
        data = desks.stage(self.root,self.first,self.inputs)
        result = desks.monitor(self.root, self.first,*data,wait=-1)
        self.assertEqual(result["stopped_by"],"no_start")
        self.assertTrue(result["invalid"])
        self.assertEqual(result["artifacts"],{})
        with self.assertRaises(ValueError):
            desks.stage(self.root,self.first,self.inputs)

    def test_canary_and_tampered_input(self):
        row = next(x for x in self.plan if x["arm"]=="candidate" and x["stage"]==1)
        canary = self.root / "source"
        for name in desks.RUNTIME:
            p = canary / name
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text("synthetic foreign answer")
        with self.assertRaisesRegex(ValueError, "Runtime files"):
            desks.stage(self.root,row,self.inputs,canary)
        self.assertFalse((self.root / "desks" / row["id"]).exists())
        file = self.inputs / (self.first["task"] + ".1.txt")
        file.write_text("tampered")
        with self.assertRaisesRegex(ValueError,"Wrong version"):
            desks.stage(self.root, self.first, self.inputs)

    def test_recovery_never_admits_late_work(self):
        desk, original, _ = desks.stage(self.root,self.first,self.inputs)
        folder = self.root/"receipts"/self.first["id"]
        folder.mkdir(parents=True)
        partial = dict(plan=self.first, state="open", utc_ns=1, artifacts={}, invalid=[],
                       materials=original, submissions=[], changed=[])
        (folder/"partial.json").write_text(json.dumps(partial))
        (desk/"final.json").write_text('{"late":1}')
        rec = desks.recover(self.root,self.first)
        self.assertEqual(rec["stopped_by"],"interruption")
        self.assertEqual(rec["duration_s"], self.first["seconds"])
        self.assertNotIn("final.json",rec["artifacts"])
        self.assertTrue(rec["invalid"])
        with self.assertRaises(ValueError):
            desks.recover(self.root,self.first)

    def test_unopened_recovery_requires_matching_desk(self):
        desk, initial, _ = desks.stage(self.root,self.first,self.inputs)
        folder = self.root/"receipts"/self.first["id"]
        folder.mkdir(parents=True)
        prior = dict(plan=self.first, state="waiting", handoff={}, materials=initial, setup_s=1)
        (folder/"partial.json").write_text(json.dumps(prior))
        (desk/"note").write_text("LEAKAGE CANARY")
        with self.assertRaises(ValueError):
            desks.recover(self.root,self.first)
        (desk/"note").unlink()
        (desk/"START").touch()
        with self.assertRaises(ValueError):
            desks.monitor(self.root,self.first,desk,initial,{},resume_wait=True,wait=0)
        (desk/"START").unlink()
        record = desks.monitor(self.root,self.first,desk,initial,{},resume_wait=True,wait=0)
        self.assertEqual(record["stopped_by"], "no_start")
        self.assertEqual(json.loads((folder/"before-interruption.json").read_bytes()),prior)

    def test_public_format_rejects_shortcuts(self):
        for data in (b'{"x":1,"x":true}',b'{"x":1.0}',b'{"x":NaN}',b'{"x":1}'+b" "*32768,
                     '{"x":1}'.encode("utf-16")):
            with self.assertRaises(ValueError):
                public.read(data)
        self.assertIsInstance(public.read(b'{"x":2}'),str)
