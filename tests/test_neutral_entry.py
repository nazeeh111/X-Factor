import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

class NeutralEntry(unittest.TestCase):
    def test_new_unconfigured_run_emits_native_packet_without_provider(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            marker = base / "called"
            fake = base / "codex"
            fake.write_text('#!/bin/sh\ntouch "$CALL_MARKER"\nexit 5\n')
            fake.chmod(0o755)
            env = dict(os.environ, PATH=str(base) + os.pathsep + os.environ["PATH"], CALL_MARKER=str(marker))
            env.pop("CODEX_THREAD_ID", None)
            output = subprocess.run([str(ROOT/"research"), "--run", str(base/"run"), "Prove a new lemma"],
                                    stdin=subprocess.DEVNULL, env=env, capture_output=True, text=True, check=True)
            self.assertFalse(marker.exists())
            self.assertEqual(json.loads(output.stdout)["objective"], "Prove a new lemma")
            self.assertNotIn("model", json.loads((base/"run"/"runtime.json").read_text()))
