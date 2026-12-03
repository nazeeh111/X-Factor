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
CORE = [sys.executable, str(ROOT / "xfactor.py")]


class Continuity(unittest.TestCase):
    def test_kill_after_model_commit_and_drift_after_verification(self):
        parent = ROOT / "tests" / ".runs"
        parent.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=parent, ignore_cleanup_errors=True) as directory:
            base = Path(directory)
            run = base / "run"
            model = base / "model.py"
            model.write_text(
                "import json, sys\nfrom pathlib import Path\n"
                "request = json.load(sys.stdin)\n"
                "with Path('calls').open('a') as out: print(request['request_id'], file=out)\n"
                "print(json.dumps(dict(request_id=request['request_id'], strategy='count', "
                "claim='two', certificate=2)))\n"
            )
            check = base / "checker.py"
            check.write_text(
                "import json, sys, time\nfrom pathlib import Path\n"
                "p = json.load(sys.stdin)\n"
                "if not Path('checking').exists():\n"
                "    Path('checking').touch()\n    time.sleep(60)\n"
                "ok = p['objective'] == 'Count the lines in input.txt' and "
                "len(Path('input.txt').read_text().splitlines()) == p['response']['certificate']\n"
                "print(json.dumps(dict(status='verified' if ok else 'unresolved', detail='line count')))\n"
            )
            data = base / "input.txt"
            data.write_text("first\nsecond\n")
            config = base / "config.json"
            config.write_text(json.dumps({"model": [sys.executable, model.name],
                                         "verifier": [sys.executable, check.name],
                                         "evidence_files": [check.name, data.name]}))
            def cli(*args):
                return json.loads(subprocess.check_output([*CORE, *map(str, args)]))

            cli("start", "Count the lines in input.txt", "--run", run, "--config", config, "--steps", "1")
            process = subprocess.Popen([*CORE, "drive", str(run)], start_new_session=True)
            try:
                deadline = time.monotonic() + 12
                while not (base / "checking").exists() and time.monotonic() < deadline:
                    time.sleep(.025)
                self.assertTrue((base / "checking").exists())
                self.assertTrue((run / "response.json").is_file())
            finally:
                if process.poll() is None:
                    os.killpg(process.pid, signal.SIGKILL)
                process.wait(timeout=5)
            self.assertEqual(cli("drive", run)["status"], "verified")
            self.assertEqual(cli("status", run)["completed"], 1)
            self.assertEqual(len((base / "calls").read_text().splitlines()), 1)
            data.write_text("first\nsecond\nthird\n")
            self.assertEqual(cli("status", run)["status"], "needs_recheck")
            self.assertEqual(cli("recheck", run)["status"], "unresolved")
            self.assertEqual(cli("status", run)["status"], "exhausted")
            self.assertEqual(len((base / "calls").read_text().splitlines()), 1)
