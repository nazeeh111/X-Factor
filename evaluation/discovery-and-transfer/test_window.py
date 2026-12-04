"""Regression test for interrupted research collection. Run with python3 -B test_window.py."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest


def wait_for(path, predicate):
    deadline = time.monotonic() + 4
    while time.monotonic() < deadline:
        if path.exists():
            data = json.loads(path.read_bytes())
            if predicate(data):
                return data
        time.sleep(0.02)
    raise AssertionError(f"Timed out waiting for {path}")


class Collection(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.desk = Path(temporary.name) / "desk"
        self.desk.mkdir()
        self.spool = self.desk.parent / "spool"

    def launch(self, seconds):
        proc = subprocess.Popen([sys.executable, "-B", str(Path(__file__).with_name("window.py")),
                                 str(self.desk), str(self.spool), "--seconds", str(seconds)],
                                stdout=subprocess.PIPE, text=True)
        def close():
            if proc.poll() is None:
                proc.kill()
            proc.wait()
            proc.stdout.close()
        self.addCleanup(close)
        self.assertEqual(proc.stdout.readline().strip(), "Clock started")
        return proc

    def submit(self, value):
        data = json.dumps(value).encode()
        staged = self.desk / "candidate.tmp"
        staged.write_bytes(data)
        staged.replace(self.desk / "final.json")
        key = sha256(data).hexdigest()
        result = wait_for(self.spool / "partial-receipt.json", lambda item: item["last"] == key)
        self.assertEqual((self.spool / (key + ".json")).read_bytes(), data)
        return result

    def test_killed_collector_retains_observations(self):
        proc = self.launch(12)
        first = self.submit(17)
        self.submit(19)
        latest = self.submit(17)
        proc.kill()
        proc.wait()
        self.assertEqual(latest, json.loads((self.spool / "partial-receipt.json").read_bytes()))
        self.assertEqual(first["last"], latest["last"])
        self.assertEqual(latest["status"], "incomplete")
        self.assertEqual(len(latest["submissions"]), 2)
        self.assertTrue(all(0 <= row["observed_seconds"] <= 12 for row in latest["submissions"]))
        self.assertNotIn("closed_seconds", latest)
        self.assertFalse((self.spool / "receipt.json").exists())

    def test_coordinator_closes_window(self):
        proc = self.launch(2)
        self.submit(17)
        self.assertEqual(proc.wait(timeout=5), 0)
        receipt = json.loads((self.spool / "receipt.json").read_bytes())
        self.assertEqual(receipt["status"], "complete")
        self.assertEqual(receipt["closed_seconds"], 2)
        self.assertEqual(len(receipt["submissions"]), 1)
        self.assertFalse((self.spool / "partial-receipt.json").exists())


if __name__ == "__main__":
    unittest.main()
