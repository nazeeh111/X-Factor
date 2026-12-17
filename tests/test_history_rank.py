"""Returning to quantitative work with closely related runs and diagnostics."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import xfactor
from integrations.prior_findings import related_findings


def results(name, claims, question, note=None):
    history = [dict(response={}, check=dict(status="partial", detail=value)) for value in claims]
    peer = dict(objective=name, history=history)
    out = related_findings([(Path("sample/state.json"), peer)], question, context_note=note)
    return [v["attempt"] for v in out]


class ReturnToMeasurement(TestCase):
    def test_one_topic_does_not_fill_the_budget_with_intermediate_steps(self):
        title = "Compute the residues."
        claims = [f"Residue {n} equals {100+n}." for n in range(1, 17)]
        self.assertEqual(results(title, claims, title), [16])
        self.assertEqual(results(title, claims, "Compute residue 4.")[0], 4)
        self.assertEqual(set(results(title, claims, "Compare residue 4 and residue 16.")[:2]), {4, 16})

    def test_written_count_selects_the_matching_reading(self):
        title = "Estimate mean calibration bias at station Lima."
        claims = [f"At station Lima with {n} sensors the bias was {n+1} K." for n in (8, 4, 6)]
        for word in ("eight", "8"):
            q = f"Which bias was observed at station Lima with {word} sensors?"
            self.assertEqual(results(title, claims, q)[0], 1)
        self.assertEqual(results(title, list(reversed(claims)), q)[0], 3)

    def test_compact_list_can_request_two_records_from_one_run(self):
        title = "Measure the latency of a communication link."
        claims = [f"The {size}-stage link has a latency of {size+3} ns." for size in (12, 14, 11)]
        for join in ("and", "or"):
            q = f"Compare the latency of a twelve- {join} 14-stage link."
            self.assertEqual(set(results(title, claims, q)), {1, 2})
        self.assertEqual(results(title, claims, "Latency of a thirteen-stage link?"), [])

    def test_related_measurements_can_share_one_ledger(self):
        title = "Measure the decay of dye in a solution."
        claims = [f"The {t} decay rate for dye in solution is 1/3." for t in ("violet", "red")]
        self.assertEqual(set(results(title, claims, "How do red and violet dye decay rates differ?")), {1, 2})

    def test_diagnostic_requires_matching_subject_count_and_current_receipt(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            file = folder / "trace.txt"
            file.write_bytes(b"reading")
            check = dict(status="unresolved", detail="A 12-port optical relay failed its latency check.",
                         evidence_sha256={file.name: sha256(file.read_bytes()).hexdigest()})
            attempt = dict(response=dict(certificate=4, request_id="check-1", claim="unchecked"), check=check)
            peer = dict(cwd=tmp, objective="Compare optical relay timing against the reference pulse.",
                        config=dict(evidence_files=[file.name], verifier=["reader"]), history=[attempt])
            pairs = [(folder / "state.json", peer)]

            def lookup(question):
                return related_findings(pairs, question, attempt_receipt=xfactor.attempt_receipt)

            query = "Why did the twelve-port optical relay disagree?"
            item, = lookup(query)
            self.assertEqual((item["kind"], item["request_id"]), ("candidate_diagnostic", "check-1"))
            self.assertNotIn("unchecked", str(item))
            self.assertEqual(lookup("Why did the twelve-port irrigation pump disagree?"), [])
            self.assertEqual(lookup("Why did the four-port optical relay disagree?"), [])
            file.write_bytes(b"correction")
            self.assertEqual(lookup(query), [])
