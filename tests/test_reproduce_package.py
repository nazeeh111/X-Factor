import hashlib
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from integrations import reproduce_package as package
import test_claim_checks
import test_manuscript as fixtures


class ReproductionPackage(unittest.TestCase):
    def setUp(self):
        self.case = fixtures.ManuscriptExport()
        self.case.setUp()
        self.addCleanup(self.case.doCleanups)
        self.run = self.case.run_dir
        self.folder = self.case.directory
        self.out = self.folder / "finding.zip"

    def cli(self, *selection, out=None, run=None, ok=True):
        proc = subprocess.run([sys.executable, package.__file__, run or self.run, *selection,
                               "--out", out or self.out], capture_output=True, text=True, timeout=20)
        self.assertEqual(proc.returncode == 0, ok, proc.stdout + proc.stderr)
        return json.loads(proc.stdout) if ok else proc.stderr

    def extract(self, path):
        dest = self.folder / "recipient"
        with ZipFile(path) as archive:
            archive.extractall(dest)
        for line in (dest / "SHA256SUMS").read_text().splitlines():
            digest, name = line.split("  ", 1)
            self.assertEqual(hashlib.sha256((dest / name).read_bytes()).hexdigest(), digest, name)
        return dest, json.loads((dest / "manifest.json").read_bytes()), json.loads((dest / "request.json").read_bytes())

    def run_checker(self, root, manifest, request):
        spec = manifest["replay"]
        result = subprocess.run(spec["argv"], cwd=root / spec["cwd"], input=json.dumps(request),
                                capture_output=True, text=True, check=True, timeout=10)
        return json.loads(result.stdout)

    def test_detached_replay_without_private_records_or_an_implicit_execution(self):
        self.case.start(verifier_scope="claim")
        checker = self.folder / "check.py"
        checker.write_text(checker.read_text() + "\nPath('runs.log').open('a').write('ran\\n')\n")
        self.case.cli("xfactor.py", "context", self.run, "Private project note 1987.")
        self.case.submit(certificate=fixtures.CERTIFICATE, claim="Private proposal 5024.",
                         learning_note={"intuition": "Private tuition 3387."})
        private = self.run / ".learner-practice"
        private.mkdir()
        (private / "session.json").write_text("Private response 4314.")
        baseline = json.loads(self.case.export())
        self.assertEqual(baseline["primary"]["statement"], fixtures.STATEMENT)
        self.cli("--attempt", "1")
        original = self.out.read_bytes()
        second = self.folder / "second.zip"
        self.cli("--attempt", "1", out=second)
        self.assertEqual(original, second.read_bytes())
        self.cli("--attempt", "1", ok=False)
        self.assertEqual(original, self.out.read_bytes())
        self.assertEqual((self.folder / "runs.log").read_text(), "ran\n")
        with ZipFile(self.out) as archive:
            self.assertEqual(set(archive.namelist()), {"manifest.json", "request.json", "SHA256SUMS", "REPRODUCE.md",
                                                      "work/check.py", "work/network.json", "work/objective.txt"})
            text = b" ".join(archive.read(name) for name in archive.namelist())
            for secret in (b"Private project", b"Private proposal", b"Private tuition", b"Private response",
                           str(self.folder).encode(), sys.executable.encode()):
                self.assertNotIn(secret, text)
        for filename in ("network.json", "objective.txt", "check.py"):
            (self.folder / filename).unlink()
        detached_run = self.folder / "detached-run"
        self.run.rename(detached_run)
        orphan = json.loads(self.case.cli("integrations/manuscript.py", detached_run))["primary"]
        self.assertEqual((orphan["evidence_status"], orphan["statement"]), ("needs_recheck", None))
        root, manifest, request = self.extract(self.out)
        self.assertEqual(manifest["effective_scope"], "claim")
        result = self.run_checker(root, manifest, request)
        self.assertEqual((result["status"], result["verified_claim"]), ("verified", fixtures.STATEMENT))
        request["response"]["certificate"]["cost"] = 6
        self.assertEqual(self.run_checker(root, manifest, request)["status"], "unresolved")

    def test_opt_in_replay_checks_the_redacted_request_before_publication(self):
        self.case.start()
        checker = self.folder / "check.py"
        original = checker.read_text()
        checker.write_text("import json,sys\nr=json.load(sys.stdin)['response']\n"
                           "ok=r.get('claim')=='Private proposal'\n"
                           "print(json.dumps(dict(status='verified' if ok else 'unresolved',"
                           " detail='result', verified_claim='Scientific result')))\n")
        self.case.submit(certificate=fixtures.CERTIFICATE, claim="Private proposal")
        self.assertIn("Detached verdict differs", self.cli("--attempt", "1", "--test-replay", ok=False))
        self.assertFalse(self.out.exists())
        self.cli("--attempt", "1")
        with ZipFile(self.out) as z:
            self.assertEqual(json.loads(z.read("manifest.json"))["replay_validation"], "not_tested")
            self.assertNotIn(b"Private proposal", z.read("request.json"))
        checker.write_text(original)
        self.case.cli("xfactor.py", "recheck", self.run)
        checked = self.folder / "tested.zip"
        self.cli("--attempt", "1", "--test-replay", out=checked)
        with ZipFile(checked) as z:
            self.assertEqual(json.loads(z.read("manifest.json"))["replay_validation"], "matched_in_fresh_directory")

    def test_conditional_export_requires_stated_premises_and_tests_them(self):
        self.case.start()
        checker = self.folder / "check.py"
        check = {"status":"conditional", "detail":"Only with the borrowed-vehicle subsidy.",
                 "verified_claim":"Cost is 2."}
        def configure():
            checker.write_text("import json\nprint(json.dumps(" + repr(check) + "))\n")
        configure()
        self.case.submit(certificate={"cost": 2})
        self.assertIn("explicit assumptions", self.cli("--attempt", "1", ok=False))
        self.assertFalse(self.out.exists())
        manuscript = json.loads(self.case.export())["primary"]
        self.assertTrue(manuscript["assumptions_unrecorded"])
        self.assertEqual(manuscript["detail"], check["detail"])
        check["assumptions"] = {"subsidy": True}
        configure()
        self.case.cli("xfactor.py", "recheck", self.run)
        self.cli("--attempt", "1", "--test-replay")
        root, manifest, request = self.extract(self.out)
        self.assertEqual(self.run_checker(root, manifest, request)["assumptions"], {"subsidy": True})
        self.assertEqual(manifest["expected_checker_output"]["status"], "conditional")

    def test_detached_replay_rejects_malformed_or_requalified_outputs(self):
        self.case.start()
        checker = self.folder / "check.py"
        for step, public in enumerate(({}, {"detail":"Standard tariff applies."})):
            checker.write_text("import json,sys\nr=json.load(sys.stdin)['response']\n"
                               "out={'status':'conditional','assumptions':{'currency':'credits'},"
                               "'verified_claim':'Cost is 2.'}\n"
                               "out.update({'detail':'Private subsidy applies.'} if 'claim' in r else "
                               + repr(public) + ")\nprint(json.dumps(out))\n")
            if step:
                self.case.cli("xfactor.py", "recheck", self.run)
            else:
                self.case.submit(certificate={"cost":2})
            error = self.cli("--attempt", "1", "--test-replay", ok=False)
            self.assertIn("conditional detail differs" if step else "invalid verdict", error)
            self.assertFalse(self.out.exists())
        self.cli("--attempt", "1")
        with ZipFile(self.out) as archive:
            manifest = json.loads(archive.read("manifest.json"))
            self.assertEqual(manifest["conditional_detail_sha256"],
                             hashlib.sha256(b"Private subsidy applies.").hexdigest())
            self.assertNotIn(b"Private subsidy applies.", archive.read("manifest.json"))

    def test_supplementary_certificate_uses_its_own_workdir_and_input_set(self):
        case = test_claim_checks.ClaimChecks()
        case.setUp()
        self.addCleanup(case.doCleanups)
        receipt = case.check_claim()
        identifier = Path(receipt["source"]).stem
        self.cli("--claim", identifier, run=case.run_dir)
        root, manifest, request = self.extract(self.out)
        self.assertEqual(request["response"], case.envelope)
        self.assertEqual(manifest["effective_scope"], "claim")
        self.assertEqual(manifest["source_record"]["role"], "supplementary")
        self.assertEqual(set(manifest["registered_evidence"]), {"work/evidence/checker.py", "work/evidence/weights.json"})
        self.assertEqual(manifest["replay"]["argv"], ["python3", "./evidence/checker.py"])
        self.assertEqual(self.run_checker(root, manifest, request)["verified_claim"], receipt["check"]["verified_claim"])
        bad = dict(receipt, response=dict(receipt["response"], certificate=[99]))
        path = Path(bad.pop("source"))
        path.write_text(json.dumps(bad))
        self.assertIn("does not match", self.cli("--claim", identifier, run=case.run_dir, out=self.folder / "bad.zip", ok=False))
        self.assertFalse((self.folder / "bad.zip").exists())

    def test_native_necklace_journey_moves_with_its_verifier_mode(self):
        fixture = fixtures.ROOT / "evaluation/journeys/necklaces"
        records = json.loads((fixture / "receipt.json").read_text())
        for name in ("check_necklaces.py", "checker.json"):
            shutil.copyfile(fixture / name, self.folder / name)
        request = json.loads(self.case.cli("research", "--native", "--run", self.run, "--knowledge", "isolated", "--involvement", "autonomous", "--config",
                             self.folder / "checker.json", records["objective"]))
        self.case.cli("xfactor.py", "submit", self.run, "-", reply=dict(request_id=request["request_id"],
                      strategy="Count rotational orbits.", claim=records["check"]["verified_claim"],
                      certificate=records["certificate"]))
        self.cli("--attempt", "1")
        (self.folder / "check_necklaces.py").unlink()
        root, manifest, request = self.extract(self.out)
        self.assertEqual(manifest["effective_scope"], "objective")
        self.assertEqual(manifest["replay"]["argv"], ["python3", "./check_necklaces.py", "--check"])
        self.assertEqual(self.run_checker(root, manifest, request)["verified_claim"], records["check"]["verified_claim"])
        request["response"]["certificate"]["count"] = 216
        self.assertEqual(self.run_checker(root, manifest, request)["status"], "unresolved")

    def test_recheck_and_later_note_are_distinct_from_registered_byte_consistency(self):
        data = self.case.start_measurements(verifier_scope="claim")
        self.case.submit(certificate={"rows": 4})
        data.write_text("[1, 1, 1, 0]")
        self.assertIn("changed", self.cli("--attempt", "1", ok=False))
        self.assertFalse(self.out.exists())
        self.case.cli("xfactor.py", "recheck", self.run)
        self.cli("--attempt", "1")
        _, manifest, _ = self.extract(self.out)
        self.assertEqual(manifest["source_record"]["recheck"], 1)
        self.assertEqual(manifest["source_record"]["original_assessment"], {"status": "verified", "scope": "claim"})
        self.assertEqual(manifest["expected_checker_output"]["verified_claim"], "3/4 registered measurements are positive.")
        self.case.cli("xfactor.py", "context", self.run, "--attempt", "1", "A private calibration correction.")
        self.assertIn("later researcher note", self.cli("--attempt", "1", out=self.folder / "late.zip", ok=False))

    def test_evidence_or_state_changes_during_export_never_publish(self):
        self.case.start(verifier_scope="claim")
        self.case.submit(certificate=fixtures.CERTIFICATE)
        old = package.digest_source
        changed = False

        def mutate(path, digest, sink=None):
            nonlocal changed
            if sink is None and not changed:
                changed = True
                path.write_bytes(path.read_bytes() + b"\n")
            return old(path, digest, sink)

        with patch.object(package, "digest_source", side_effect=mutate), self.assertRaisesRegex(ValueError, "changed"):
            package.export(self.run, self.out, attempt=1)
        self.assertFalse(self.out.exists())
        self.case.cli("xfactor.py", "recheck", self.run)
        def edit_state(path, digest, sink=None):
            if sink is None:
                self.case.state.write_bytes(self.case.state.read_bytes() + b"\n")
            return old(path, digest, sink)
        with patch.object(package, "digest_source", side_effect=edit_state), self.assertRaisesRegex(ValueError, "changed"):
            package.export(self.run, self.out, attempt=1)
        self.assertFalse(self.out.exists())

    def test_isolated_python_checker_replays_with_its_interpreter_flags(self):
        self.case.start(verifier=[sys.executable, "-IBS", "check.py", "--verify"])
        checker = self.folder / "check.py"
        checker.write_text("import sys\n"
                           "assert sys.flags.isolated and sys.flags.dont_write_bytecode and sys.flags.no_site\n"
                           "assert sys.argv[1:] == ['--verify']\n" + checker.read_text())
        self.case.submit(certificate=fixtures.CERTIFICATE, claim="Private proposed answer.")
        self.cli("--attempt", "1", "--test-replay")
        root, manifest, request = self.extract(self.out)
        self.assertEqual(manifest["replay"]["argv"], ["python3", "-IBS", "./check.py", "--verify"])
        self.assertEqual(set(request["response"]), {"request_id", "certificate"})
        self.assertEqual(self.run_checker(root, manifest, request)["verified_claim"], fixtures.STATEMENT)

    def test_recipe_preserves_separate_flags_and_keeps_custom_arguments_private(self):
        def recipe(*args):
            return package.python_recipe(["python3.12", *args], self.folder, {self.folder / "check.py"})

        self.assertEqual(recipe("-I", "-BS", "check.py", "--check"),
                         ["python3", "-I", "-BS", "./check.py", "--check"])
        for argv in (("-I",), ("-IBS", "missing.py"), ("-O", "check.py"),
                     ("-c", "check.py"), ("-m", "check.py"), ("-B", "check.py", "private"),
                     ("check.py", "--verify", "other")):
            with self.subTest(argv=argv):
                self.assertIsNone(recipe(*argv))

    def test_unregistered_checker_runtime_requires_manual_setup(self):
        self.case.start(verifier=[sys.executable, "-B", "check.py", "private-engine-argument"],
                        evidence_files=["network.json", "objective.txt"])
        self.case.submit(certificate=fixtures.CERTIFICATE)
        self.cli("--attempt", "1")
        root, manifest, _ = self.extract(self.out)
        self.assertEqual(manifest["replay"], {"environment": "operator supplied"})
        self.assertFalse((root / "work/check.py").exists())
        self.assertNotIn("private-engine-argument", (root / "manifest.json").read_text())

    def test_registered_private_session_is_refused(self):
        private = self.run / ".learner-practice"
        self.case.start(evidence_root=str(private), evidence_files=["session.json"])
        private.mkdir()
        (private / "session.json").write_text('{"response":"private exercise"}')
        self.case.submit(certificate=fixtures.CERTIFICATE)
        self.assertIn("Private project data", self.cli("--attempt", "1", ok=False))
        self.assertFalse(self.out.exists())

    def test_simultaneous_publishers_leave_one_complete_archive(self):
        self.case.start()
        self.case.submit(certificate=fixtures.CERTIFICATE)
        def publish():
            try:
                package.export(self.run, self.out, attempt=1)
            except (ValueError, FileExistsError):
                return False
            return True
        with ThreadPoolExecutor(max_workers=3) as workers:
            won = list(workers.map(lambda _: publish(), range(3)))
        self.assertEqual(sum(won), 1)
        _, manifest, _ = self.extract(self.out)
        self.assertEqual(manifest["expected_checker_output"]["verified_claim"], fixtures.STATEMENT)
