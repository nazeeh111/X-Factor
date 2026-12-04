import json
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ENGINE = Path(__file__).resolve().parents[1] / "xfactor.py"
AREAS = ("literature", "status", "overlap")
SOURCE = "https://example.org/preprint"
OBJECTIVE_URL = "https://reports.example/recurrence?revision=2&case=positive#theorem-1"
UNRELATED_URL = "https://reports.example/recurrence?revision=3&case=negative#theorem-2"
NARROW_OBSERVATION = "Theorem 1 covers positive starting values through 128. Larger values are outside its scope."


def assessment(phase="intake", available=True):
    return {
        "phase": phase,
        "scope": "Preprint index and official problem page, query for this statement and its accepted alias.",
        "coverage": {
            area: {"status": "checked" if available else "unavailable",
                   "detail": "Compared scoped results" if available else "Index access denied"}
            for area in AREAS
        },
        "sources": [{
            "url": SOURCE, "title": "Example preprint", "version": "2025-01-01",
            "accessed_on": datetime.now(timezone.utc).date().isoformat(), "observation": "Example structural obstruction",
        }] if available else [],
    }


class ResearchProtocol(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.run = self.folder / "run"
        verifier = self.folder / "check.py"
        verifier.write_text(
            'import json, sys\n'
            'packet = json.load(sys.stdin)\n'
            'assert packet["objective"] == "Example investigation"\n'
            'verified = packet["response"].get("certificate") == 42\n'
            'print(json.dumps(dict(status="verified" if verified else "unresolved", detail="Exact fixture")))\n',
            encoding="utf-8",
        )
        self.write_config()

    def write_config(self, **kwargs):
        self.config = self.folder / "config.json"
        self.config.write_text(json.dumps({
            "live_research": True,
            "verifier": [sys.executable, "check.py"],
            **kwargs,
        }), encoding="utf-8")

    def engine(self, *args, response=None, success=True):
        result = subprocess.run(
            [sys.executable, str(ENGINE), *map(str, args)], text=True,
            input=json.dumps(response) if response is not None else None,
            capture_output=True,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return result

    def start(self, steps=8):
        self.engine("start", "Example investigation", "--config", self.config,
                    "--steps", steps, "--run", self.run)

    def start_source(self):
        objective = self.folder / "objective.txt"
        objective.write_bytes(f" {OBJECTIVE_URL}\r\n".encode())
        result = subprocess.run(
            [sys.executable, str(ENGINE.with_name("research")), "--native", "--learning", "off",
             "--goal-file", str(objective), "--run", str(self.run)], text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        packet = json.loads(result.stdout)
        self.assertEqual(packet["objective"], objective.read_bytes().decode())
        self.assertEqual(packet["research_check"]["objective_url"], OBJECTIVE_URL)
        return packet

    def packet(self):
        return json.loads(self.engine("next", self.run).stdout)

    def submit(self, packet, success=True, **fields):
        return self.engine("submit", self.run, "-", success=success, response={
            "request_id": packet["request_id"], "strategy": "Find a test",
            "claim": "Fixture claim", "sources": [], **fields,
        })

    def change(self, target, trigger, evidence):
        return {"to": target, "trigger": trigger, "rationale": "An example obstruction",
                "next_test": "Check the smaller subclaim against a counterexample", "evidence": evidence}

    def test_intake_pathway_switches_and_novelty_refresh(self):
        self.start()
        first = self.packet()
        self.assertEqual(first["pathway"]["mode"], "focused")
        self.assertEqual(first["research_check"]["required"], "intake")
        denied = self.submit(first, success=False, certificate=42)
        self.assertIn("required intake", denied.stderr)
        self.assertEqual(first, self.packet())
        pursue = self.change("moonshot", "structural_bottleneck", [SOURCE])
        intake = self.submit(first, research_check=assessment(), pathway_change=pursue,
                             certificate=42)
        self.assertEqual(json.loads(intake.stdout)["status"], "unresolved")
        self.engine("recheck", self.run, success=False)
        second = self.packet()
        self.assertEqual(second["pathway"]["mode"], "moonshot")
        self.assertEqual(second["pathway"]["attempt"], 1)
        self.assertEqual(second["research_check"]["latest_intake"]["sources"][0]["url"], SOURCE)
        self.submit(second, pathway_change=self.change("focused", "falsifiable_subclaim", [999]),
                    success=False)
        self.submit(second, pathway_change=self.change("focused", "falsifiable_subclaim", [1]),
                    novelty_review="Exact candidate")
        third = self.packet()
        self.assertEqual(third["pathway"]["mode"], "focused")
        self.assertEqual(third["pathway"]["previous"], "moonshot")
        self.assertEqual(third["research_check"]["required"], "novelty")
        self.assertEqual(third["research_check"]["novelty_candidate"], "Exact candidate")
        novelty = assessment("novelty")
        self.submit(third, research_check=dict(novelty, candidate="Different candidate"), success=False)
        verdict = self.submit(third, research_check=dict(novelty, candidate="Exact candidate"),
                              certificate=42)
        self.assertEqual(json.loads(verdict.stdout)["status"], "verified")
        report = self.engine("report", self.run).stdout
        self.assertIn("Model-reported novelty research assessment", report)
        self.assertIn("Exact candidate", report)

    def test_reopening_same_novelty_claim_requires_new_assessment(self):
        self.start()
        self.submit(self.packet(), research_check=assessment())
        claim = "Exact candidate"
        self.submit(self.packet(), novelty_review=claim,
                    research_check=dict(assessment("novelty"), candidate=claim))
        self.submit(self.packet(), novelty_review=claim, certificate=42)
        pending = self.packet()["research_check"]
        self.assertEqual((pending["required"], pending["novelty_candidate"]), ("novelty", claim))
        self.submit(self.packet(), certificate=42)
        self.assertEqual(self.packet()["research_check"]["required"], "novelty")

    def test_focused_intake_can_finish_with_independent_certificate_in_one_round(self):
        self.start(1)
        response = self.submit(self.packet(), research_check=assessment(), certificate=42)
        self.assertEqual(json.loads(response.stdout)["status"], "verified")
        self.assertIn("Model-reported intake", self.engine("report", self.run).stdout)

    def test_aged_pending_packet_requires_fresh_intake(self):
        self.start()
        self.submit(self.packet(), research_check=assessment())
        old = self.packet()
        path = self.run / "state.json"
        state = json.loads(path.read_text())
        state["history"][0]["research"]["assessment"]["recorded_on"] = "2020-01-01"
        state["pending"]["research_check"]["latest_intake"]["recorded_on"] = "2020-01-01"
        path.write_text(json.dumps(state))
        self.submit(old, success=False, certificate=42)
        fresh = self.packet()
        self.assertNotEqual(old["request_id"], fresh["request_id"])
        self.assertEqual(fresh["research_check"]["required"], "intake")
        self.submit(fresh, research_check=assessment())
        self.assertEqual(json.loads(self.submit(self.packet(), certificate=42).stdout)["status"], "verified")

    def test_equipping_checker_preserves_live_policy(self):
        self.start()
        cfg = json.loads(self.config.read_text())
        del cfg["live_research"]
        self.config.write_text(json.dumps(cfg))
        self.engine("equip", self.run, "--config", self.config)
        self.assertTrue(self.packet()["research_check"]["enforced_intake"])

    def test_unavailable_access_keeps_certification_possible(self):
        self.start(2)
        self.submit(self.packet(), research_check=assessment(available=False))
        packet = self.packet()
        self.assertIsNone(packet["research_check"]["required"])
        self.assertEqual(packet["research_check"]["latest_intake"]["coverage"]["status"]["status"],
                         "unavailable")
        self.assertEqual(json.loads(self.submit(packet, certificate=42).stdout)["status"], "verified")

    def test_source_intake_rejects_substitution_and_records_narrow_scope(self):
        first = self.start_source()
        review = assessment()
        review["sources"][0]["url"] = UNRELATED_URL
        denied = self.submit(first, research_check=review, success=False)
        self.assertIn("exact requested_url", denied.stderr)

        target = dict(status="opened", requested_url=OBJECTIVE_URL, url=UNRELATED_URL)
        review["objective_source"] = target
        denied = self.submit(first, research_check=review, success=False)
        self.assertIn("observed redirect", denied.stderr)

        target["url"] = OBJECTIVE_URL
        denied = self.submit(first, research_check=review, success=False)
        self.assertIn("dated intake source", denied.stderr)
        self.assertEqual(first, self.packet())

        review["sources"].append(dict(review["sources"][0], url=OBJECTIVE_URL,
                                      version="revision 2", observation=NARROW_OBSERVATION))
        for altered in (OBJECTIVE_URL.partition("#")[0], OBJECTIVE_URL.replace("revision=2", "revision=3")):
            target["requested_url"] = altered
            denied = self.submit(first, research_check=review, success=False)
            self.assertIn("exact requested_url", denied.stderr)
        target["requested_url"] = OBJECTIVE_URL
        result = json.loads(self.submit(first, research_check=review).stdout)
        self.assertEqual(result["status"], "unresolved")
        self.assertTrue(result["research_checkpoint"])
        latest = self.packet()["research_check"]["latest_intake"]
        self.assertEqual(latest["objective_source"], target)
        self.assertEqual(latest["sources"][1], review["sources"][1])
        self.assertIn(NARROW_OBSERVATION, self.engine("report", self.run).stdout)

    def test_source_intake_preserves_reported_redirect_and_version(self):
        first = self.start_source()
        review = assessment()
        redirected = "https://archive.example/recurrence-v2.pdf#page=4"
        review["sources"][0].update(url=redirected, version="revision 2", observation=NARROW_OBSERVATION)
        target = dict(status="opened", requested_url=OBJECTIVE_URL, url=redirected,
                      detail="The requested revision and theorem redirected to the revision 2 PDF, page 4.")
        self.submit(first, research_check=dict(review, objective_source=target))
        latest = self.packet()["research_check"]["latest_intake"]
        self.assertEqual(latest["objective_source"], target)
        self.assertEqual(latest["sources"], review["sources"])

    def test_source_intake_requires_a_specific_access_limitation(self):
        first = self.start_source()
        review = assessment()
        target = dict(status="unavailable", requested_url=OBJECTIVE_URL)
        review["objective_source"] = target
        denied = self.submit(first, research_check=review, success=False)
        self.assertIn("attempted route and limitation", denied.stderr)

        target["detail"] = "Opened the assigned URL and reached a login page. The revision and theorem are unconfirmed."
        self.submit(first, research_check=review)
        checkpoint = self.packet()["research_check"]
        self.assertIsNone(checkpoint["required"])
        self.assertEqual(checkpoint["latest_intake"]["objective_source"], target)
        self.assertEqual(checkpoint["latest_intake"]["sources"], review["sources"])

    def test_saved_source_packet_retains_its_original_contract(self):
        first = self.start_source()
        state_path = self.run / "state.json"
        state = json.loads(state_path.read_text())
        del state["pending"]["research_check"]["objective_url"]
        state_path.write_text(json.dumps(state))

        reply = self.submit(first, research_check=assessment())
        self.assertTrue(json.loads(reply.stdout)["research_checkpoint"])
        checkpoint = self.packet()["research_check"]
        self.assertIsNone(checkpoint["required"])
        self.assertNotIn("objective_source", checkpoint["latest_intake"])
        self.assertIn("Model-reported intake", self.engine("report", self.run).stdout)

    def test_bad_and_stale_source_dates(self):
        self.start()
        packet = self.packet()
        review = assessment()
        review["sources"][0]["url"] = "file:///tmp/report"
        denied = self.submit(packet, research_check=review, success=False)
        self.assertIn("absolute HTTP or HTTPS", denied.stderr)
        review["sources"][0]["url"] = SOURCE
        review["sources"][0]["accessed_on"] = "9999-12-31"
        denied = self.submit(packet, research_check=review, success=False)
        self.assertIn("in the future", denied.stderr)
        review["sources"][0]["accessed_on"] = "2020-01-01"
        self.submit(packet, research_check=review)
        recorded = self.packet()["research_check"]["latest_intake"]
        self.assertEqual(recorded["stale_sources"], [SOURCE])
        self.assertEqual(recorded["coverage"]["status"]["status"], "limited")

    def test_matching_peer_remains_a_lead_until_live_intake(self):
        self.write_config(live_research=False)
        self.start()
        self.submit(self.packet(), certificate=42)
        self.run = self.folder / "fresh"
        self.write_config(reuse_verified=True)
        self.start()
        first = self.packet()
        self.assertEqual(first["research_check"]["required"], "intake")
        self.assertEqual(first["related"][0]["prior_claim"], "Exact fixture")
        self.assertEqual(first["related"][0]["evidence"]["status"], "unresolved")

    def test_command_research_and_legacy_adapters(self):
        adapter = self.folder / "adapter.py"
        adapter.write_text(
            "import json, sys\n"
            "packet = json.load(sys.stdin)\n"
            "reply = dict(request_id=packet['request_id'], strategy='Fixture', claim='Fixture')\n"
            "if packet.get('research_check', {}).get('required') == 'intake':\n"
            f"    reply['research_check'] = {assessment(available=False)!r}\n"
            "else:\n"
            "    reply['certificate'] = 42\n"
            "print(json.dumps(reply))\n", encoding="utf-8",
        )
        argv = [sys.executable, "adapter.py"]
        self.write_config(model=argv)
        self.start(2)
        result = json.loads(self.engine("drive", self.run).stdout)
        self.assertEqual((result["status"], result["completed"]), ("verified", 2))
        self.run = self.folder / "legacy"
        self.write_config(model=argv, live_research=False)
        self.start(1)
        first_packet = self.packet()
        # A saved prompt from before the research protocol must still accept its reply.
        state_path = self.run / "state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        self.assertNotIn("research_check", state["pending"])
        result = self.submit(first_packet, certificate=42)
        self.assertEqual(json.loads(result.stdout)["status"], "verified")


if __name__ == "__main__":
    unittest.main()
