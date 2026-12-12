import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class ResearchInterface(unittest.TestCase):
    def setUp(self):
        folder = ROOT / "tests" / ".runs"
        folder.mkdir(exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=folder, ignore_cleanup_errors=True)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.run = self.root / "run"

    def cmd(self, name, *args, ok=True):
        result = subprocess.run([sys.executable, ROOT / name, *args], capture_output=True, text=True)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0)

    def test_known_solution_requires_no_model(self):
        output = self.cmd("research","--native","--run",self.run,"Sum of three cubes for 42")
        self.assertEqual(output["status"], "verified")
        state = json.loads((self.run / "state.json").read_text())
        self.assertEqual([h["origin"] for h in state["history"]], ["established record"])

    def test_catalog_and_raw_input(self):
        goal = self.root / "goals.md"
        raw = b"https://www.claymath.org/millennium/p-vs-np/\r\n"
        goal.write_bytes(raw)
        received = self.cmd("research","--native","--goal-file",goal,"--run",self.run)
        self.assertEqual(received["objective"].encode(),raw)
        self.assertEqual(received["brief_origin"],"project catalog")

    def test_project_card_controls_the_scope_of_a_recognized_problem(self):
        name = "Sum of three cubes for 42"
        brief = {
            "statement": "Decide whether three nonnegative integer cubes can sum to 42.",
            "assumptions": ["Each integer is nonnegative."],
            "success_criteria": ["Give a nonnegative witness or exclude all such triples."],
            "sources": [], "prior_status": "Unchecked", "as_of": "2026-12-04",
        }
        catalog = self.root / "catalog"
        catalog.mkdir()
        (catalog / "problem.json").write_text(json.dumps({"names": [name], "brief": brief}))
        packet = self.cmd("research", "--native", "--run", self.run, "--catalog", catalog, name)
        state = json.loads((self.run / "state.json").read_text())
        self.assertEqual(state["history"], [])
        self.assertEqual(state["config"]["brief"], brief)
        self.assertEqual(packet["objective"], name)
        self.assertEqual(packet["brief_origin"], "project catalog")
        self.assertEqual(packet["research_check"]["required"], "intake")
        self.assertNotIn("established", state["config"])
        self.assertNotIn("verifier", state["config"])

    def test_configured_scope_survives_a_model_interpretation_and_new_equipment(self):
        def brief(statement):
            return dict(statement=statement, assumptions=[statement], sources=[],
                        success_criteria=[statement], prior_status="Unchecked", as_of="2026-12-04")
        configured = brief("Bound the response on every allowed load.")
        narrow = brief("Bound the response on the measured load.")
        config = self.root / "settings.json"
        config.write_text(json.dumps({"brief": configured}))
        packet = self.cmd("research", "--native", "--run", self.run, "--config", config, "Find the bound.")
        response = self.root / "candidate.json"
        response.write_text(json.dumps(dict(request_id=packet["request_id"], strategy="Sample",
                                            claim="One load passed", brief=narrow)))
        self.cmd("xfactor.py", "submit", self.run, response)
        self.assertEqual(self.cmd("xfactor.py", "next", self.run)["brief"], configured)

        config.write_text(json.dumps({"memory": False}))
        self.cmd("xfactor.py", "equip", self.run, "--config", config)
        self.assertEqual(self.cmd("xfactor.py", "next", self.run)["brief"], configured)
        manuscript = self.cmd("integrations/manuscript.py", self.run)
        self.assertEqual(manuscript["question_scope"]["statement"], configured["statement"])

        revised = brief("Bound the response at zero load.")
        config.write_text(json.dumps({"brief": revised}))
        self.cmd("xfactor.py", "equip", self.run, "--config", config)
        self.assertEqual(self.cmd("xfactor.py", "next", self.run)["brief"], revised)

    def test_old_fallback_certificate_remains_a_subclaim_on_resume(self):
        name = "Sum of three cubes for 42"
        self.cmd("research", "--native", "--run", self.run, name)
        path = self.run / "state.json"
        state = json.loads(path.read_text())
        state["config"].update(
            catalog_source=str(self.root / "card.json"),
            brief={"statement": "Require all three integers to be nonnegative."})
        path.write_text(json.dumps(state))
        restored = self.cmd("xfactor.py", "status", self.run)
        self.assertEqual(restored["status"], "active")
        self.assertEqual(restored["latest"]["verifier_scope"], "claim")
        self.assertLess(min(state["history"][0]["response"]["certificate"]), 0)
        manuscript = self.cmd("integrations/manuscript.py", self.run)
        self.assertEqual(manuscript["primary"]["verifier_scope"], "claim")
        self.assertEqual(self.cmd("research", "--resume", self.run)["objective"], name)

    def test_established_run_detects_a_changed_bundled_checker(self):
        checkout = self.root / "checkout"
        checkout.mkdir()
        for name in ("research", "xfactor.py", "research_policy.py"):
            shutil.copy2(ROOT / name, checkout / name)
        shutil.copytree(ROOT / "integrations", checkout / "integrations")
        subprocess.run([sys.executable, checkout / "research", "Sum of three cubes for 42",
                        "--run", self.run], check=True, capture_output=True)
        checker = checkout / "integrations" / "three_cubes.py"
        with checker.open("a") as stream:
            stream.write("\n# Revised since the original check.\n")
        self.assertTrue(self.cmd("xfactor.py", "status", self.run)["latest"]["needs_recheck"])
        self.assertEqual(self.cmd("xfactor.py", "recheck", self.run)["status"], "verified")

    def test_project_card_owns_its_checker_and_evidence_directory(self):
        catalog = self.root / "catalog"
        catalog.mkdir()
        goal = "Sum of three cubes for 42"
        (catalog / "card.json").write_text(json.dumps({
            "names": [goal], "brief": {"statement": goal}, "config": "tools.json",
        }))
        (catalog / "tools.json").write_text(json.dumps({
            "verifier": [sys.executable, "project_check.py"], "evidence_files": ["project_check.py"],
        }))
        (catalog / "project_check.py").write_text('print(\'{"status":"unresolved","detail":"Project rules"}\')')
        self.cmd("research", goal, "--catalog", catalog, "--native", "--run", self.run)
        state = json.loads((self.run / "state.json").read_text())
        self.assertEqual(Path(state["cwd"]), catalog.resolve())
        self.assertEqual(state["config"]["verifier"][-1], "project_check.py")
        self.assertNotIn("established", state["config"])

    def test_equip_invalidates_request_and_rechecks_original(self):
        goal = "Represent 36 as a sum of three integer cubes."
        self.cmd("xfactor.py","start",goal,"--run",self.run,"--steps","1")
        packet = self.cmd("xfactor.py","next",self.run)
        config = self.root / "checked.json"
        config.write_text(json.dumps({"verifier":[sys.executable,str(ROOT/"integrations"/"three_cubes.py")]}))
        self.cmd("xfactor.py","equip",self.run,"--config",config)
        fresh = self.cmd("xfactor.py","next",self.run)
        self.assertNotEqual(packet["request_id"],fresh["request_id"])
        answer = {"request_id":packet["request_id"],"strategy":"construct","claim":"witness","certificate":[1,2,3]}
        path = self.root/"reply.json"
        path.write_text(json.dumps(answer))
        self.cmd("xfactor.py","submit",self.run,path,ok=False)
        answer["request_id"] = fresh["request_id"]
        path.write_text(json.dumps(answer))
        self.assertEqual(self.cmd("xfactor.py","submit",self.run,path)["status"],"verified")
        self.cmd("xfactor.py","equip",self.run,"--config",config)
        self.assertEqual(self.cmd("xfactor.py","status",self.run)["latest"]["status"],"verified")
        config.write_text(json.dumps(dict(json.loads(config.read_text()), verifier_scope="objective")))
        self.cmd("xfactor.py","equip",self.run,"--config",config)
        self.assertEqual(self.cmd("xfactor.py","status",self.run)["latest"]["status"],"unresolved")
        self.assertEqual(self.cmd("xfactor.py","recheck",self.run)["status"],"verified")
        self.assertEqual(self.cmd("xfactor.py","status",self.run)["completed"],1)
