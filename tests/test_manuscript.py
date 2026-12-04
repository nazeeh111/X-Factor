from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
ROUTE = ROOT / "examples" / "plug-in"
STATEMENT = "The minimum total route cost from S to T is 7."
CERTIFICATE = {"cost": 7, "route": ["S", "A", "B", "T"], "labels": {"S": 0, "A": 2, "B": 3, "T": 7}}


class ManuscriptExport(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.run_dir = self.directory / "run"
        self.state = self.run_dir / "state.json"
        self.config = self.directory / "checker.json"

    def cli(self, program, *args, reply=None):
        result = subprocess.run([sys.executable, ROOT / program, *args],
                                input=json.dumps(reply) if reply is not None else None,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def start(self, *, objective=None, **settings):
        for name in ("network.json", "objective.txt", "check.py"):
            shutil.copyfile(ROUTE / name, self.directory / name)
        goal_file = self.directory / "objective.txt"
        if objective is not None:
            goal_file.write_text(objective)
        config = dict(verifier=[sys.executable, "check.py"],
                      evidence_files=["network.json", "objective.txt", "check.py"])
        self.config.write_text(json.dumps(dict(config, **settings)))
        self.cli("xfactor.py", "start", "--run", self.run_dir, "--config", self.config,
                 "--goal-file", goal_file)

    def submit(self, **fields):
        request = json.loads(self.cli("xfactor.py", "next", self.run_dir))
        response = dict(request_id=request["request_id"], claim="Unchecked claim payload",
                        strategy="Private strategy text") | fields
        self.cli("xfactor.py", "submit", self.run_dir, "-", reply=response)
        return request["request_id"]

    def export(self, *flags):
        return self.cli("integrations/manuscript.py", self.run_dir, *flags)

    def assessment(self, phase, sources, **fields):
        return dict(phase=phase, scope="Test registry and indexed papers", sources=sources,
                    coverage={area: {"status": "checked", "detail": "Tested within the named index."}
                              for area in ("literature", "status", "overlap")}, **fields)

    def test_background_review_tracks_refresh_without_rebinding_primary(self):
        self.start(live_research=True)
        today = datetime.now(timezone.utc).date().isoformat()
        sources = [dict(url="https://records.test/earlier-theorem", title="Earlier theorem",
                        version="v1", accessed_on=today, observation="A broader result may imply this claim.")]
        wider = "Every instance satisfies this broader research statement."
        self.submit(research_check=self.assessment("intake", sources), novelty_review=wider)
        self.submit(research_check=self.assessment("novelty", sources, candidate=wider))
        self.submit(novelty_review=wider)
        default = json.loads(self.export())
        self.assertNotIn(wider, json.dumps(default))
        chosen = json.loads(self.export("--review-attempt", "2"))
        previous = chosen["literature"]["background_assessments"][0]
        self.assertEqual((previous["candidate"], previous["review_status"]), (wider, "refresh_pending"))
        self.assertEqual(chosen["primary"], default["primary"])
        self.assertEqual(chosen["literature"]["exact_claim_reviews"], [])

    def test_verified_check_and_exact_literature_binding(self):
        self.start(live_research=True, sources=["https://reader:secret@records.test/paper"])
        today = datetime.now(timezone.utc).date().isoformat()
        locations = [f"https://records.test/paper?id={number}#result" for number in (1, 2)]
        sources = [dict(url=url, title="Test record", version="v1", accessed_on=today,
                        observation="Recorded overlap applies only to the old cases.") for url in locations]
        different = "The global optimum is 7 for every network."
        self.submit(research_check=self.assessment("intake", sources), novelty_review=different)
        self.submit(research_check=self.assessment("novelty", sources, candidate=different))
        request = self.submit(certificate=CERTIFICATE, novelty_review=STATEMENT,
                              research_check=self.assessment("novelty", sources, candidate=STATEMENT))
        before = self.state.read_bytes()
        output = self.export()
        packet = json.loads(output)
        self.assertEqual(output, self.export())
        self.assertEqual(before, self.state.read_bytes())
        self.assertEqual(packet["version"], 2)
        self.assertEqual(packet["objective"], (ROUTE / "objective.txt").read_text())
        primary = packet["primary"]
        self.assertEqual(primary["role"], "primary")
        self.assertEqual(primary["scope"], "checker_statement")
        self.assertEqual(primary["statement"], STATEMENT)
        self.assertEqual(primary["record"]["request_id"], request)
        self.assertEqual(primary["certificate"], CERTIFICATE)
        self.assertEqual(set(primary["evidence_sha256"]), {"network.json", "objective.txt", "check.py"})
        reviews = packet["literature"]["exact_claim_reviews"]
        self.assertEqual([review["candidate"] for review in reviews], [STATEMENT])
        self.assertEqual(len(set(reviews[0]["source_ids"])), 2)
        self.assertEqual([source["url"] for source in packet["sources"]], ["https://records.test/paper"] * 2)
        self.assertTrue(all(source["shortened_locator"] for source in packet["sources"]))
        exact = self.export("--exact-source-locators")
        self.assertEqual([source["url"] for source in json.loads(exact)["sources"]], locations)
        for private in (different, "Unchecked claim payload", "Private strategy text", "reader:secret", str(self.directory)):
            self.assertNotIn(private, output + exact)
        self.assertEqual(packet["literature"]["other_review_attempts"], [2])
        self.assertNotIn("background_assessments", packet["literature"])
        annotated = json.loads(self.export("--review-attempt", "2"))
        self.assertEqual(annotated["primary"], primary)
        self.assertEqual(annotated["literature"]["exact_claim_reviews"], reviews)
        self.assertEqual([r["candidate"] for r in annotated["literature"]["background_assessments"]],
                         [different])
        invalid = subprocess.run([sys.executable, ROOT / "integrations/manuscript.py",
                                  self.run_dir, "--review-attempt", "1"], text=True, capture_output=True)
        self.assertNotEqual(invalid.returncode, 0)
        self.assertIn("completed novelty assessment", invalid.stderr)
        self.assertEqual(before, self.state.read_bytes())
        self.assertNotIn("?id=1", output)

    def test_registered_input_drift_and_removal_withdraw_the_checked_statement(self):
        self.start()
        self.submit(certificate=CERTIFICATE)
        self.assertEqual(json.loads(self.export())["primary"]["scope"], "checker_statement")
        input_path = self.directory / "network.json"
        input_path.write_bytes(input_path.read_bytes() + b"\n")
        for remove in (False, True):
            if remove:
                input_path.unlink()
            output = self.export()
            primary = json.loads(output)["primary"]
            self.assertEqual(primary["scope"], "unresolved")
            self.assertEqual(primary["evidence_status"], "needs_recheck")
            self.assertEqual(primary["evidence_sha256"], {})
            self.assertNotIn(STATEMENT, output)
            self.assertNotIn("certificate", primary)

    def test_supplementary_receipt_cannot_close_the_original_objective(self):
        self.start()
        request_id = self.submit()
        proof = self.directory / "proof.json"
        proof.write_text(json.dumps(dict(request_id=request_id, certificate=CERTIFICATE)))
        receipt = json.loads(self.cli("xfactor.py", "check-claim", self.run_dir, "--attempt", "1",
                                      "--config", self.config, "--certificate", proof))
        packet = json.loads(self.export())
        self.assertEqual(packet["primary"]["scope"], "unresolved")
        scoped, = packet["supplementary"]
        self.assertEqual(scoped["role"], "supplementary")
        self.assertEqual(scoped["scope"], "scoped_claim")
        self.assertEqual(scoped["statement"], STATEMENT)
        receipt_path = Path(receipt["source"]).resolve().relative_to(self.run_dir.resolve())
        self.assertEqual(scoped["record"]["path"], receipt_path.as_posix())
        (self.directory / "network.json").unlink()
        scoped, = json.loads(self.export())["supplementary"]
        self.assertEqual(scoped["scope"], "unresolved")
        self.assertEqual(scoped["evidence_status"], "needs_recheck")
        self.assertIsNone(scoped["statement"])
        (self.run_dir / receipt_path).unlink()
        self.assertEqual(json.loads(self.export())["supplementary"], [])

    def test_primary_statement_covers_one_requirement_of_a_broader_objective(self):
        objective = "Certify the shortest route and reproduce the benchmark timing from the source."
        benchmark = "Independently reproduce the source timing."
        reported_result = "The source benchmark takes exactly 21 milliseconds."
        brief = dict(statement=objective, success_criteria=["Certify the shortest route.", benchmark])
        checker_name = "route_only.py"
        (self.directory / checker_name).write_text('''import json
from pathlib import Path
import sys
from check import OBJECTIVE, verify

packet = json.load(sys.stdin)
assert packet["objective"] == Path("objective.txt").read_text()
packet["objective"] = OBJECTIVE
print(json.dumps(verify(packet, json.loads(Path("network.json").read_text()))))
''')
        self.start(objective=objective, brief=brief, verifier=[sys.executable, checker_name],
                   evidence_files=[checker_name, "check.py", "network.json", "objective.txt"])
        self.cli("xfactor.py", "next", self.run_dir)
        pending = json.loads(self.export())
        self.assertEqual(pending["primary"]["scope"], "unresolved")
        self.assertEqual(pending["supplementary"], [])
        self.submit(certificate=CERTIFICATE, claim=f"{STATEMENT} {reported_result}")
        output = self.export()
        packet = json.loads(output)
        primary = packet["primary"]
        self.assertEqual(packet["objective"], objective)
        self.assertIn(benchmark, packet["question_scope"]["success_criteria"])
        self.assertEqual((primary["role"], primary["scope"]), ("primary", "checker_statement"))
        self.assertEqual(primary["checker_status"], "verified")
        self.assertEqual(primary["statement"], STATEMENT)
        self.assertEqual(packet["supplementary"], [])
        self.assertNotIn(reported_result, output)

    def test_legacy_verdict_does_not_promote_an_unsupported_candidate_or_priority(self):
        self.start(evidence_files=[])
        self.assertEqual(json.loads(self.export())["primary"]["scope"], "unresolved")
        self.submit(certificate=CERTIFICATE)
        state = json.loads(self.state.read_text())
        state.pop("learning")
        state["history"][-1]["check"].pop("verified_claim")
        state["history"][-1].pop("origin")
        self.state.write_text(json.dumps(state))
        packet = json.loads(self.export())
        primary = packet["primary"]
        self.assertEqual(primary["checker_status"], "verified")
        self.assertEqual(primary["scope"], "unresolved")
        self.assertEqual(primary["evidence_status"], "unregistered")
        self.assertIsNone(primary["statement"])
        self.assertEqual(packet["literature"]["exact_claim_reviews"], [])
        self.assertNotIn("certificate", primary)

    def test_source_objective_keeps_the_intake_record_and_redirect(self):
        requested = "https://records.test/collection?id=7#claim"
        opened = "https://records.test/paper?version=2#claim"
        self.cli("research", requested, "--run", self.run_dir, "--native", "--learning", "off")
        sources = [dict(url=opened, title="Test paper", version="v2",
                        accessed_on=datetime.now(timezone.utc).date().isoformat(),
                        observation="The paper studies the three-node case.")]
        self.submit(research_check=self.assessment("intake", sources, objective_source=dict(
            requested_url=requested, url=opened, status="opened", detail="Redirected to version 2.")))
        packet = json.loads(self.export("--exact-source-locators"))
        self.assertEqual(packet["objective"], requested)
        assigned = packet["literature"]["intake"]["objective_source"]
        self.assertEqual(assigned["status"], "opened")
        self.assertEqual(assigned["detail"], "Redirected to version 2.")
        self.assertEqual(packet["sources"][0]["id"], assigned["source_id"])
        self.assertEqual(packet["sources"][0]["url"], opened)


if __name__ == "__main__":
    unittest.main()
