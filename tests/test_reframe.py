import hashlib
from pathlib import Path
import tempfile
import unittest

import xfactor


class ReframeTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.run = Path(self.directory.name)
        observation = b"commissioning data"
        (self.run / "evidence.txt").write_bytes(observation)
        self.finding = {
            "status": "partial",
            "detail": "first diagnostic",
            "verified_claim": "The log limits the assembly to 48 settings.",
            "compatible_settings": 48,
            "evidence_sha256": {"evidence.txt": hashlib.sha256(observation).hexdigest()},
        }

    def packet(self, previous, current):
        response = {
            "strategy": "Fit the commissioning data",
            "claim": "A nominal setting fits",
            "next_action": "Check the remaining possibilities",
        }
        state = {
            "status": "active",
            "config": {"memory": False},
            "cwd": str(self.run),
            "objective": "Calibrate the assembly",
            "id": "calibration",
            "steps": 4,
            "pending": None,
            "history": [{"response": response, "check": check} for check in (previous, current)],
        }
        return xfactor.prompt(self.run, state)

    def test_reframes_only_a_repeated_checked_result(self):
        current = dict(self.finding, detail="second diagnostic")
        packet = self.packet(self.finding, current)
        self.assertEqual(packet["reframe"]["attempts"], [1, 2])
        self.assertEqual(packet["reframe"]["checked_scope"], current["verified_claim"])
        self.assertEqual(packet["reframe"]["objective"], packet["objective"])
        self.assertEqual(packet["remaining"], 2)

        changes = {
            "verified_claim": "The log limits the assembly to 96 settings.",
            "compatible_settings": 96,
            "status": "conditional",
            "evidence_sha256": {"evidence.txt": hashlib.sha256(b"older data").hexdigest()},
        }
        for field, value in changes.items():
            with self.subTest(field=field):
                previous = dict(self.finding, **{field: value})
                self.assertNotIn("reframe", self.packet(previous, current))

    def test_legacy_findings_keep_exact_equality_rule(self):
        for status in ("partial", "conditional"):
            with self.subTest(status=status):
                check = {"status": status, "detail": "a repeated legacy finding"}
                identical = self.packet(check, dict(check))
                self.assertEqual(identical["reframe"]["checked_scope"], check["detail"])
                self.assertNotIn("reframe", self.packet(check, dict(check, detail="different wording")))


if __name__ == "__main__":
    unittest.main()
