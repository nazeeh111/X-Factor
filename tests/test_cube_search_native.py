import itertools
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "integrations"))
from cube_search import native_search, search
sys.path.pop(0)


def packet(n, radius):
    return {"objective": f"Sum of three cubes for {n}", "input": {"radius": radius}}


def oracle(radius):
    bases = range(-radius, radius + 1)
    first = {}
    for number, (a, b) in enumerate(itertools.combinations_with_replacement(bases, 2), 1):
        for c in range(b, radius + 1):
            first.setdefault(a**3 + b**3 + c**3, ([a, b, c], number))
    return first


class CubeSearch(unittest.TestCase):
    def test_plain_python_against_all_small_sorted_triples(self):
        with patch.dict(os.environ, X_FACTOR_CUBE_SEARCH_BIN=""):
            for r in range(5):
                known = oracle(r)
                for n in range(-3 * r**3 - 1, 3 * r**3 + 2):
                    result = search(packet(n, r))
                    expected = known.get(n, (None, (r + 1) * (2 * r + 1)))
                    self.assertEqual((result["witness"], result["pairs_checked"]), expected)
                    self.assertEqual("scope" in result, n not in known)

    def test_arbitrary_integers_and_invalid_packets_never_need_rust(self):
        with patch.dict(os.environ, X_FACTOR_CUBE_SEARCH_BIN="/missing/cube-search"):
            for n in (10**200, -10**100):
                result = search(packet(n, 5))
                self.assertIsNone(result["witness"])
                self.assertEqual(result["pairs_checked"], 66)
            for radius in (-1, 501, True, "5", None, 1.5):
                self.assertIn("error", search(packet(42, radius)))
            self.assertIn("error", search(dict(objective="unrecognized", input={"radius": 2})))

    def test_malformed_native_witness_and_counts_are_refused(self):
        for value in (([0, 0, 1], 4), ([0, 0, 0], 1), ([-3, 0, 3], 1),
                      ([1, 0, -1], 1), ([0, False, 0], 4), (None, 1), (None, 15.0)):
            with self.subTest(value=value), patch("subprocess.run") as runner:
                runner.return_value.stdout = json.dumps(value)
                with self.assertRaises(ValueError):
                    native_search("fixture", 0, 2)


@unittest.skipUnless(shutil.which("rustc"), "native cube checks require optional rustc")
class NativeCubeSearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = ROOT / "tests" / ".runs"
        root.mkdir(exist_ok=True)
        folder = tempfile.TemporaryDirectory(dir=root)
        cls.addClassCleanup(folder.cleanup)
        cls.work = Path(folder.name)
        cls.binary = str(cls.work / "cube-search")
        subprocess.run(["rustc", "--edition=2021", "-O", "-D", "warnings",
                        ROOT / "integrations/cube_search.rs", "-o", cls.binary], check=True)

    def test_all_small_targets_and_radius_boundaries(self):
        with patch.dict(os.environ, X_FACTOR_CUBE_SEARCH_BIN=self.binary):
            for r in range(4):
                known = oracle(r)
                for n in range(-3 * r**3, 3 * r**3 + 1):
                    result = search(packet(n, r))
                    expected = known.get(n, (None, (r + 1) * (2 * r + 1)))
                    self.assertEqual((result["witness"], result["pairs_checked"]), expected)
            for n in (-375000000, 375000000, 42, -36, 0):
                data = packet(n, 500)
                with patch.dict(os.environ, X_FACTOR_CUBE_SEARCH_BIN=""):
                    reference = search(data)
                self.assertEqual(search(data), reference)

    def test_kernel_refuses_invalid_arguments(self):
        for args in ([], ["ab", "4"], ["1", "-1"], ["1", "501"], ["8", "1"],
                     ["0", "1", "extra"], [str(-(2**63)), "1"]):
            run = subprocess.run([self.binary, *args], capture_output=True)
            self.assertEqual(run.returncode, 2, args)
            self.assertFalse(run.stdout)

    def test_research_tool_observation_matches_python(self):
        for name, binary in (("python", ""), ("rust", self.binary)):
            with patch.dict(os.environ, X_FACTOR_CUBE_SEARCH_BIN=binary):
                run = self.work / name / "run"
                goal = "Sum of three cubes for 36"
                request = json.loads(subprocess.check_output([sys.executable, ROOT / "research", "--native",
                                     "--learning", "off", "--run", run, goal], stderr=subprocess.PIPE))
                response = dict(request_id=request["request_id"], strategy="Search bounded triples",
                                claim="Find a witness", tool_call={"name": "cube_search", "input": {"radius": 15}})
                receipt = json.loads(subprocess.check_output([sys.executable, ROOT / "xfactor.py", "submit", run, "-"],
                                     input=json.dumps(response).encode()))
                witness, pairs = oracle(15)[36]
                self.assertEqual(receipt["observation"], dict(witness=witness, pairs_checked=pairs, radius=15))
                self.assertEqual(receipt["status"], "unresolved")
                second = json.loads(subprocess.check_output([sys.executable, ROOT / "xfactor.py", "next", run]))
                intake = dict(phase="intake", scope="Offline identity check", sources=[], coverage={
                    area: {"status": "unavailable", "detail": "Offline fixture"}
                    for area in ("literature", "status", "overlap")})
                candidate = dict(request_id=second["request_id"], strategy="Check the observed triple",
                                 claim="Existence for 36", certificate=receipt["observation"]["witness"],
                                 research_check=intake)
                verdict = json.loads(subprocess.check_output([sys.executable, ROOT / "xfactor.py", "submit", run, "-"],
                                     input=json.dumps(candidate).encode()))
                self.assertEqual(verdict["status"], "verified")
                self.assertEqual(verdict["verified_claim"], "There exist three integers whose cubes sum to 36.")


if __name__ == "__main__":
    unittest.main()
