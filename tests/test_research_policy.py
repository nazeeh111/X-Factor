import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import xfactor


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

    def test_local_intake_shorthand_records_only_inapplicable_coverage(self):
        import research_policy
        reason = "Only the supplied finite table is being counted."
        check = research_policy.assessment({"local_calculation": reason})
        self.assertEqual(check["phase"], "intake")
        self.assertEqual(check["sources"], [])
        for area in ("literature", "status", "overlap"):
            self.assertEqual(check["coverage"][area], {"status":"not_applicable", "detail":reason})
        with self.assertRaises(ValueError):
            research_policy.assessment({"local_calculation": " "})
        with self.assertRaises(ValueError):
            research_policy.assessment({"local_calculation": reason, "phase": "novelty"})
        with self.assertRaises(ValueError):
            research_policy.record({"history":[]}, {"research_check":{"local_calculation": reason}},
                                   objective_url="https://example.org/study")

    def test_intake_pathway_switches_and_novelty_refresh(self):
        self.start()
        first = self.packet()
        self.assertEqual(first["pathway"]["mode"], "focused")
        self.assertEqual(first["research_check"]["required"], "intake")
        denied = self.submit(first, success=False, certificate=42)
        self.assertIn("required intake", denied.stderr)
        self.assertEqual(first, self.packet())
        pursue = self.change("moonshot", "structural_bottleneck", [SOURCE])
        intake = self.submit(first, research_check=assessment(), pathway_change=pursue)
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
        self.assertNotIn("relabeling or symmetry", first["instructions"])
        self.assertIn("relabeling or symmetry", third["instructions"])
        novelty = assessment("novelty")
        self.submit(third, research_check=dict(novelty, candidate="Different candidate"), success=False)
        verdict = self.submit(third, research_check=dict(novelty, candidate="Exact candidate"),
                              certificate=42)
        self.assertEqual(json.loads(verdict.stdout)["status"], "verified")
        report = self.engine("report", self.run).stdout
        self.assertIn("Model-reported novelty research assessment", report)
        self.assertIn("Exact candidate", report)

    def test_ready_certificate_is_checked_even_when_the_method_changes_on_the_last_round(self):
        self.start(steps=1)
        reply = self.submit(self.packet(), research_check=assessment(), certificate=42,
                            pathway_change=self.change("moonshot", "frontier_scale", [SOURCE]))
        self.assertEqual(json.loads(reply.stdout)["status"], "verified")
        state = json.loads((self.run / "state.json").read_bytes())
        self.assertEqual(state["history"][0]["research"]["pathway"]["mode"], "moonshot")
        self.assertEqual(len(state["history"]), 1)

    def test_revise_probe_in_place_from_new_evidence(self):
        self.start()
        initial = self.change("moonshot", "structural_bottleneck", [SOURCE])
        self.submit(self.packet(), research_check=assessment(), pathway_change=initial)
        revised = dict(initial, next_test="Test whether the complementary counts separate the two cases.", evidence=[1])
        self.submit(self.packet(), success=False, pathway_change=revised)
        archive = assessment()
        archive["sources"][0]["accessed_on"] = "2001-01-01"
        self.submit(self.packet(), success=False, research_check=archive,
                    pathway_change=dict(revised, evidence=[SOURCE]))
        self.submit(self.packet(), certificate=13)
        self.submit(self.packet(), success=False, pathway_change=dict(initial, evidence=[2]))
        self.submit(self.packet(), pathway_change=dict(revised, evidence=[2]))
        packet = self.packet()
        self.assertEqual(packet["pathway"]["attempt"], 3)
        self.assertEqual(packet["pathway"]["mode"], "moonshot")
        self.assertIn(revised["next_test"], packet["guidance"])
        self.assertEqual(json.loads(self.engine("progress", self.run).stdout)["next_action"], packet["guidance"])

    def test_failed_probe_can_return_to_focused_research(self):
        self.start()
        self.submit(self.packet(), research_check=assessment(),
                    pathway_change=self.change("moonshot", "structural_bottleneck", [SOURCE]))
        self.submit(self.packet(), success=False, pathway_change=self.change("focused", "probe_refuted", [1]))
        rejected = self.submit(self.packet(), certificate=13)
        self.assertEqual(json.loads(rejected.stdout)["status"], "unresolved")
        self.submit(self.packet(), pathway_change=self.change("focused", "probe_refuted", [2]))
        self.assertEqual(self.packet()["pathway"]["mode"], "focused")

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

    def test_resume_prompts_for_the_scientific_phase_and_counts_checked_failures(self):
        self.start()
        self.submit(self.packet(), research_check=assessment())
        work = self.packet()
        self.assertNotIn("accessed_on", work["instructions"])
        self.submit(work, certificate=13)
        one = self.packet()
        self.assertNotIn("different premise", one["guidance"])
        self.submit(one, certificate=17)
        two = self.packet()
        self.assertIn("different premise", two["guidance"])
        self.submit(two, novelty_review="An exact restricted result")
        review = self.packet()
        self.assertIn("accessed_on", review["instructions"])
        self.assertIn("relabeling or symmetry", review["instructions"])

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

    def test_live_equip_checks_a_subclaim_without_closing_the_goal(self):
        self.start(2)
        self.submit(self.packet(), research_check=assessment())
        self.write_config(evidence_files=["check.py"])
        self.engine("equip", self.run, "--config", self.config)
        packet = self.packet()
        self.assertEqual(packet["verifier_scope"], "claim")
        result = json.loads(self.submit(packet, certificate=42, verifier_scope="objective",
                                        claim="All remaining questions are solved.").stdout)
        self.assertEqual((result["status"], result["verifier_scope"]), ("verified", "claim"))
        self.assertEqual(json.loads(self.engine("recheck", self.run).stdout), result)
        status = json.loads(self.engine("status", self.run).stdout)
        self.assertEqual((status["status"], status["completed"], status["latest"]), ("exhausted", 2, result))
        self.assertIn("original objective remains open", self.engine("report", self.run).stdout)
        self.engine("extend", self.run, 1)
        self.assertEqual(json.loads(self.engine("drive", self.run).stdout)["remaining"], 1)
        self.write_config(verifier_scope="objective", evidence_files=["check.py"])
        self.engine("equip", self.run, "--config", self.config)
        self.assertEqual(json.loads(self.engine("recheck", self.run).stdout)["status"], "verified")
        self.assertEqual(json.loads(self.engine("status", self.run).stdout)["status"], "verified")
        self.assertIn("Verification scope: subclaim.", self.engine("report", self.run).stdout)
        self.engine("extend", self.run, 1, success=False)
        self.write_config(verifier_scope="unreviewed")
        self.engine("equip", self.run, "--config", self.config, success=False)

    def test_recheck_can_equip_corrected_source_and_check_the_saved_certificate(self):
        data = self.folder / "value.txt"
        data.write_text("42")
        checker = self.folder / "check.py"
        checker.write_text(checker.read_text().replace(
            '== 42', '== int(open("value.txt").read())'))
        self.write_config(verifier_scope="claim", evidence_files=["check.py", "value.txt"])
        self.start()
        original = self.packet()
        self.submit(original, research_check=assessment(), certificate=42)
        waiting = self.packet()
        data.write_text("43")
        stale = json.loads(self.engine("status", self.run).stdout)
        self.assertTrue(stale["latest"]["needs_recheck"])

        # A reviewed replacement may omit live_research and use the default claim scope.
        replacement = self.folder / "corrected.py"
        replacement.write_text(checker.read_text())
        self.config.write_text(json.dumps({
            "verifier": [sys.executable, "corrected.py"],
            "evidence_files": ["corrected.py", "value.txt"],
        }))
        verdict = json.loads(self.engine("recheck", self.run, "--config", self.config).stdout)
        self.assertEqual(verdict["status"], "unresolved")
        self.assertEqual(verdict["evidence_sha256"], {
            name: hashlib.sha256((self.folder / name).read_bytes()).hexdigest()
            for name in ("corrected.py", "value.txt")
        })
        state = json.loads((self.run / "state.json").read_text())
        self.assertEqual(len(state["history"]), 1)
        self.assertEqual(state["history"][0]["response"]["request_id"], original["request_id"])
        self.assertEqual(state["history"][0]["check"]["status"], "verified")
        self.assertEqual(state["rechecks"][0]["attempt"], 1)
        self.assertEqual(state["rechecks"][0]["revision"], 1)
        self.assertEqual(state["rechecks"][0]["check"], verdict)

        fresh = self.packet()
        self.assertIn("research_check", fresh)
        self.assertEqual(fresh["verifier_scope"], "claim")
        self.assertEqual(fresh["remaining"], waiting["remaining"])
        self.assertNotEqual(fresh["request_id"], waiting["request_id"])
        self.assertIn("stale or missing request_id", self.submit(waiting, success=False, certificate=43).stderr)
        self.assertEqual(fresh["previous"][0]["revised_from"]["current_record"], {"attempt": 1, "recheck": 1})
        checked = json.loads(self.submit(fresh, certificate=43).stdout)
        self.assertEqual((checked["status"], checked["verifier_scope"]), ("verified", "claim"))

        waiting = self.packet()
        data.write_text("44")
        checked = json.loads(self.engine("recheck", self.run, "--config", self.config).stdout)
        self.assertEqual(checked["status"], "unresolved")
        refreshed = self.packet()
        self.assertNotEqual(waiting["request_id"], refreshed["request_id"])
        self.assertEqual(refreshed["remaining"], waiting["remaining"])

    def test_pending_packet_withdraws_changed_evidence_and_refreshes_its_id(self):
        self.start(5)
        self.submit(self.packet(), research_check=assessment())
        self.write_config(evidence_files=["check.py"])
        self.engine("equip", self.run, "--config", self.config)
        for _ in range(2):
            self.submit(self.packet(), certificate=42)
        waiting = self.packet()
        self.assertIn("reframe", waiting)
        checker = self.folder / "check.py"
        original = checker.read_bytes()
        checker.write_bytes(original + b"\n# Updated checker evidence\n")
        self.submit(waiting, success=False, certificate=42)
        fresh = json.loads(self.engine("drive", self.run).stdout)
        self.assertNotEqual(fresh["request_id"], waiting["request_id"])
        self.assertNotIn("reframe", fresh)
        for item in fresh["previous"][-2:]:
            self.assertTrue(item["check"]["needs_recheck"])
            self.assertNotIn("evidence_sha256", item["check"])
        self.assertTrue(json.loads(self.engine("status", self.run).stdout)["latest"]["needs_recheck"])
        checker.write_bytes(original)
        restored = self.packet()
        self.assertNotEqual(restored["request_id"], fresh["request_id"])
        self.assertIn("reframe", restored)
        self.assertEqual(restored["remaining"], waiting["remaining"])

    def test_resume_older_unbound_live_verdict_without_rewriting_on_read(self):
        self.start(5)
        self.submit(self.packet(), research_check=assessment())
        self.engine("equip", self.run, "--config", self.config)
        self.submit(self.packet(), certificate=42)
        self.engine("recheck", self.run)
        state_file = self.run / "state.json"
        old = json.loads(state_file.read_text())
        old["config"].pop("verifier_scope")
        old["history"][-1]["check"].pop("verifier_scope")
        old["rechecks"][-1]["check"].pop("verifier_scope")
        old["status"] = "verified"
        state_file.write_text(json.dumps(old))
        original = state_file.read_bytes()
        status = json.loads(self.engine("status", self.run).stdout)
        self.assertEqual((status["status"], status["latest"]["verifier_scope"]), ("active", "claim"))
        self.assertEqual(state_file.read_bytes(), original)
        resumed = json.loads(self.engine("drive", self.run).stdout)
        self.assertEqual(resumed["previous"][-1]["check"]["verifier_scope"], "claim")

    def test_explicit_claim_checker_cannot_close_by_reusing_a_peer(self):
        self.write_config(live_research=False, reuse_verified=True)
        self.start()
        self.submit(self.packet(), certificate=42)
        self.run = self.folder / "claim_only"
        self.write_config(live_research=False, reuse_verified=True, verifier_scope="claim")
        self.start(1)
        status = json.loads(self.engine("drive", self.run).stdout)
        self.assertEqual((status["status"], status["latest"]["verifier_scope"]), ("exhausted", "claim"))
        self.assertEqual(status["completed"], 1)

    def test_recent_packet_uses_superseding_recheck_and_reads_evidence_once(self):
        self.write_config(live_research=False, verifier_scope="claim", evidence_files=["check.py"])
        self.start(6)
        for _ in range(4):
            self.submit(self.packet(), certificate=42)
        state = json.loads((self.run / "state.json").read_text())
        with mock.patch.object(xfactor, "evidence_snapshot", wraps=xfactor.evidence_snapshot) as snapshot:
            recent = xfactor.recent_checks(state)
            self.assertEqual(snapshot.call_count, 1)
            self.assertTrue(all(r["check"]["status"] == "verified" for r in recent))
            path = self.folder / "check.py"
            path.write_text(path.read_text().replace("== 42", "== 43"))
            self.assertTrue(all(r["check"]["needs_recheck"] for r in xfactor.recent_checks(state)))
            self.assertEqual(snapshot.call_count, 2)
        self.assertEqual(json.loads(self.engine("recheck", self.run).stdout)["status"], "unresolved")
        self.submit(self.packet(), certificate=43)
        older = self.packet()["previous"][-2]["check"]
        self.assertEqual(older["status"], "unresolved")
        self.assertFalse(older.get("needs_recheck", False))
        self.assertEqual(older["evidence_sha256"], json.loads(self.engine("status", self.run).stdout)["latest"]["evidence_sha256"])

    def test_recheck_keeps_an_expired_live_intake_open(self):
        self.start()
        self.submit(self.packet(), research_check=assessment(), certificate=42)
        state_file = self.run / "state.json"
        state = json.loads(state_file.read_text())
        state["history"][0]["research"]["assessment"]["recorded_on"] = "2020-01-01"
        state_file.write_text(json.dumps(state))
        self.assertEqual(json.loads(self.engine("recheck", self.run).stdout)["status"], "verified")
        self.assertEqual(json.loads(self.engine("status", self.run).stdout)["status"], "active")
        self.assertEqual(self.packet()["research_check"]["required"], "intake")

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
        work = self.packet()
        self.assertNotIn("research_check.objective_source", work["instructions"])
        self.assertEqual(work["research_check"]["objective_url"], OBJECTIVE_URL)
        latest = work["research_check"]["latest_intake"]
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
