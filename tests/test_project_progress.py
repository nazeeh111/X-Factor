"""A project can find its saved runs without running a model or following directory links."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

RESEARCH = Path(__file__).resolve().parents[1] / "research"


class ProjectProgress(unittest.TestCase):
    def test_lists_recent_checkpoints_from_a_subdirectory(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp).resolve()
            (project / ".git").mkdir()
            nested = project / "lab"
            nested.mkdir()
            def recent(*args):
                return json.loads(subprocess.check_output([str(RESEARCH), "--progress", *args], cwd=nested))

            self.assertEqual(recent()["runs"], [])
            directory = project / "research-runs"
            directory.mkdir()
            for number, name in enumerate(["first", "second", "interrupted"], 1):
                run = directory / name
                run.mkdir()
                checkpoint = run / "state.json"
                checkpoint.write_text(json.dumps({"objective": name, "status": "active", "steps": 4,
                                                  "history": [{}]}) if number < 3 else "{")
                os.utime(checkpoint, (number, number))
            (directory / "linked").symlink_to(directory / "first", target_is_directory=True)
            full = recent()
            self.assertEqual(full["total"], 3)
            self.assertEqual([r["recorded_status"] for r in full["runs"]], ["unreadable","active","active"])
            self.assertEqual(full["runs"][1]["objective"], "second")
            self.assertEqual(full["runs"][1]["completed_rounds"], 1)
            self.assertEqual(recent("--limit", "1")["runs"], full["runs"][:1])
