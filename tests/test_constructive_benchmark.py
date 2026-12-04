"""Exercise the two public commands and check fidelity to the original family."""
import json
from pathlib import Path
import random
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

CLI = Path(__file__).resolve().parents[1] / "evaluation" / "constructive-search" / "benchmark.py"


def cli(*args, code=0):
    run = subprocess.run([sys.executable, "-B", str(CLI), *map(str, args)],
                         capture_output=True, text=True)
    if run.returncode != code:
        raise AssertionError(f"exit {run.returncode}: {run.stdout} {run.stderr}")
    return json.loads(run.stdout) if run.stdout else run.stderr


class ConstructiveBenchmarkTests(unittest.TestCase):
    def test_frozen_family_and_calibration_reproduced(self):
        api = runpy.run_path(str(CLI))
        with api["archive"]() as bundle:
            references = json.loads(bundle.read("referee/control-results.json"))
            for case, generator, seed in (("case-a", "generate_design", 915182843),
                                           ("case-b", "generate_network", 763019721)):
                instance, weak = api[generator](random.Random(seed))
                self.assertEqual(instance, json.loads(bundle.read(f"{case}/instance.json")))
                calibration_rng = random.Random(38042 if case == "case-a" else 38109)
                with api["trusted_checks"](bundle, case, instance) as checks:
                    controls, result = api["calibrate"](case, instance, weak, checks, calibration_rng)
                self.assertEqual(controls["start"], json.loads(bundle.read(f"{case}/baseline.json"))["certificate"])
                for name in ("weak", "start", "pilot"):
                    self.assertEqual(result["scores"][name], references[case][name])

    def test_seeded_prepare_and_strict_grading(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            suite = root / "suite"
            receipt = cli("prepare", suite, "--seed", "763")
            pin = receipt["commitment"]
            self.assertEqual(pin, cli("prepare", root / "replica", "--seed", "763")["commitment"])
            self.assertNotEqual(pin, cli("prepare", root / "different", "--seed", "764")["commitment"])
            for case in ("case-a", "case-b"):
                original = (suite / case / "instance.json").read_bytes()
                self.assertNotEqual(original, (root / "different" / case / "instance.json").read_bytes())
                self.assertEqual(original, (root / "replica" / case / "instance.json").read_bytes())
                self.assertEqual({p.name for p in (suite / case).iterdir()},
                                 {"instance.json", "baseline.json", "check.py", "native.py",
                                  "config.json", "objective.txt", "SOURCES.md"})
                controls = receipt["cases"][case]
                self.assertTrue(controls["headroom_demonstrated"])
                self.assertTrue(controls["weaker_control_confirmed"])
                result = cli("grade", suite, case, suite / case / "baseline.json", "--commitment", pin)
                self.assertEqual(result["score"], controls["scores"]["start"])
                self.assertEqual(list(result["checks"].values()), [result["score"]] * 2)
            self.assertIn("already exists", cli("prepare", suite, code=2))
            candidate = root / "submission.json"
            args = ("grade", suite, "case-a", candidate, "--commitment", pin)
            self.assertEqual(cli(*args, code=1)["status"], "missing")
            for raw in ('{"certificate":', '{"certificate":3,"certificate":4}', '{"certificate":{"selected":[0,0]}}'):
                candidate.write_text(raw)
                self.assertEqual(cli(*args, code=1)["status"], "invalid")

            self.assertIn("commitment digest mismatch", cli(*args[:-1], "0" * 64, code=2))
            # A rewritten manifest cannot authorize evaluator code in a suite.
            marker = root / "executed"
            checker = suite / "case-a" / "check.py"
            checker.write_text(f"from pathlib import Path\nPath({str(marker)!r}).touch()\n")
            self.assertIn("suite file digest mismatch", cli(*args, code=2))
            api = runpy.run_path(str(CLI))
            manifest_path = suite / "COMMITMENT.json"
            manifest = json.loads(manifest_path.read_bytes())
            manifest["sha256"]["case-a/check.py"] = api["digest"](checker.read_bytes())
            manifest_path.write_bytes(api["encode"](manifest))
            changed = api["digest"](manifest_path.read_bytes())
            self.assertIn("untrusted participant source", cli(*args[:-1], changed, code=2))
            self.assertFalse(marker.exists())

    def test_default_seed_replay_and_unfavorable_controls(self):
        api = runpy.run_path(str(CLI))
        with TemporaryDirectory() as temp:
            root = Path(temp)
            default = cli("prepare", root / "one")
            seed = json.loads((root / "one/referee/seed.json").read_bytes())["seed"]
            self.assertEqual(cli("prepare", root / "two", "--seed", seed)["commitment"], default["commitment"])
        instance = {"group_size": 20, "take_per_group": 4, "rows": [[[1]*6, [1]*6] for _ in range(80)]}
        first = {"selected": [20*g + i for g in range(4) for i in range(4)]}
        with api["archive"]() as bundle, api["trusted_checks"](bundle, "case-a", instance) as checks:
            _, summary = api["calibrate"]("case-a", instance, first, checks, random.Random(403))
        self.assertFalse(summary["weaker_control_confirmed"])
        self.assertFalse(summary["headroom_demonstrated"])


if __name__ == "__main__":
    unittest.main()
