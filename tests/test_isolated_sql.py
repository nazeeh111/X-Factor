import hashlib
import json
import os
import signal
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "integrations" / "isolated_sql.py"
COMMAND = [sys.executable, "-I", "-S", str(ADAPTER)]
CASE = ROOT / "evaluation" / "containment"


def execute(argv, payload):
    result = subprocess.run(argv, input=json.dumps(payload), capture_output=True, text=True,
                            cwd=ROOT, timeout=10, check=False)
    return result.returncode, json.loads(result.stdout)


class NumericSQL(unittest.TestCase):
    def test_missing_runtime_uses_static_fallback(self):
        # Simulate a Python build without its optional SQLite module.
        code = ('import runpy,sys; sys.modules["sqlite3"]=None; '
                'runpy.run_path(sys.argv[1],run_name="__main__")')
        status, note = execute([sys.executable, "-I", "-S", "-c", code, str(ADAPTER)],
                               {"input": {"sql": "SELECT 4", "parameters": []}})
        self.assertNotEqual(status, 0)
        self.assertIn("Read the source as data", note["research_failure"])
        source = json.loads((CASE / "scale.json").read_bytes())
        # The same reference data can be verified directly when SQL is absent.
        certificate = {name: sum((value - source["reference_mg"]) ** 2 for value in values)
                       for name, values in source["readings_mg"].items()}
        status, checked = execute([sys.executable, "-I", "-S", str(CASE / "check_scale.py")],
                                  {"objective": source["objective"], "response": {"certificate": certificate}})
        self.assertEqual((status, checked["status"]), (0, "verified"))

    def test_wrong_interpreter_mode_fails_closed(self):
        status, note = execute([sys.executable, "-S", str(ADAPTER)], {})
        self.assertNotEqual(status, 0)
        self.assertIn("Python -I -S", note["research_failure"])

    @unittest.skipUnless(os.name == "posix" and hasattr(signal, "setitimer"), "POSIX deadline")
    def test_kernel_deadline_stops_idle_worker(self):
        with subprocess.Popen(COMMAND, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as worker:
            try:
                self.assertEqual(worker.wait(timeout=6), -signal.SIGALRM)
            finally:
                worker.kill()


@unittest.skipUnless(os.name == "posix" and sys.version_info >= (3, 12), "optional POSIX Python 3.12+ runtime")
class NumericSQLCalculations(unittest.TestCase):
    def test_denied_capabilities_and_bounded_result(self):
        controls = [
            ("ATTACH DATABASE ':memory:' AS another", []),
            ("PRAGMA query_only", []),
            ("SELECT count(*) FROM sqlite_schema", []),
            ("SELECT random()", []),
            ("SELECT 1 UNION ALL SELECT 2", []),
            ("SELECT 1.5", []),
            ("SELECT ?", [True]),
            ("SELECT ?", [2**63]),
            ("SELECT 1", list(range(17))),
            ("SELECT 1" + " " * 8192, []),
        ]
        for query, parameters in controls:
            with self.subTest(sql=query[:35], parameters=parameters):
                status, note = execute(COMMAND, {"input": {"sql": query, "parameters": parameters}})
                self.assertNotEqual(status, 0)
                self.assertEqual(set(note), {"research_failure"})
        # A finite sum intentionally exceeds the configured VM work budget.
        query = ("WITH RECURSIVE counter(x) AS (VALUES(0) UNION ALL SELECT x+1 FROM counter "
                 "WHERE x < 1000000) SELECT sum(x) FROM counter")
        status, note = execute(COMMAND, {"input": {"sql": query, "parameters": []}})
        self.assertNotEqual(status, 0)
        self.assertIn("VM work limit", note["research_failure"])

    def test_scale_series_through_registered_capability_and_independent_checker(self):
        source = json.loads((CASE / "scale.json").read_bytes())
        sql = (CASE / "scale.sql").read_text()
        directory = ROOT / "tests" / ".runs"
        directory.mkdir(exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=directory, ignore_cleanup_errors=True)
        self.addCleanup(temp.cleanup)
        run = Path(temp.name)

        def cli(*args, payload=None):
            status, reply = execute([sys.executable, str(ROOT / "xfactor.py"), *map(str, args)], payload)
            self.assertEqual(status, 0, reply)
            return reply

        def submit(**fields):
            request = cli("next", run)
            payload = dict(request_id=request["request_id"], strategy="Measure the registered samples",
                           claim="Compute both sums of squared errors", **fields)
            return cli("submit", run, "-", payload=payload)

        cli("start", source["objective"], "--run", run, "--config", CASE / "config.json",
            "--steps", "4", "--knowledge", "isolated")
        readings = {}
        for name, samples in source["readings_mg"].items():
            params = [source["reference_mg"], *samples]
            reply = submit(tool_call={"name": "numeric_sql", "input": {"sql": sql, "parameters": params}})
            self.assertEqual(reply["status"], "unresolved")
            observation = reply["observation"]
            self.assertEqual(observation["parameters"], params)
            self.assertEqual(observation["sql_sha256"], hashlib.sha256(sql.encode()).hexdigest())
            self.assertEqual(observation["limits"]["sqlite_heap_bytes"], 8 * 1024 * 1024)
            readings[name] = observation["integer"]
        self.assertEqual(readings, {"baseline": 10, "shifted_final_reading": 31})
        stale = submit(certificate={"baseline": 10, "shifted_final_reading": 10})
        self.assertEqual(stale["status"], "unresolved")
        checked = submit(certificate=readings)
        self.assertEqual(checked["status"], "verified")
        self.assertEqual(set(checked["evidence_sha256"]), {"scale.json", "check_scale.py"})


if __name__ == "__main__":
    unittest.main()
