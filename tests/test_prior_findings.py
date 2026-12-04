from pathlib import Path
import unittest

from integrations.prior_findings import related_findings


class PriorFindings(unittest.TestCase):
    def test_partial_lemma_survives_a_failed_final_attempt_and_needs_revalidation(self):
        peer = {
            "objective": "Resolve the lattice extension conjecture",
            "history": [
                {"response": {"claim": "All dimensions are solved"},
                 "check": {"status": "partial", "verified_claim": "Dimension two has a parity obstruction", "detail": "Checked for d=2"}},
                {"response": {"claim": "Extend by symmetry"},
                 "check": {"status": "unresolved", "detail": "Symmetry assumption failed"}},
            ],
        }
        pairs = [(Path("run/state.json"), peer)]
        lead, = related_findings(iter(pairs), "Test the parity obstruction for cubic cells")
        self.assertEqual((lead["attempt"], lead["prior_claim"]), (1, "Dimension two has a parity obstruction"))
        self.assertEqual(lead["evidence"]["status"], "unresolved")
        peer["rechecks"] = [{"attempt": 1, "check": {"status": "unresolved", "detail": "Invalid boundary case"}}]
        self.assertEqual(related_findings(iter(pairs), "Test the parity obstruction for cubic cells"), [])

    def test_registered_withdrawal_has_a_locator_without_reviving_the_old_conclusion(self):
        evidence = {"measurements.json": "a" * 64}
        supported = {"status": "partial", "detail": "Mapped the measured phases.",
                     "verified_claim": "The observed residues have distinct labels.", "evidence_sha256": evidence}
        rejected = {"status": "unresolved", "detail": "Alias collision at the clock experiment.",
                    "evidence_sha256": {"measurements.json": "b" * 64}}
        initial = {"status": "unresolved", "detail": "Awaiting measurements."}
        peer = {"objective": "Calibrate an instrument", "config": {"evidence_files": ["measurements.json"]}, "history": [
            {"response": {"claim": "unchecked-marker", "sources": ["private-marker"]}, "check": initial},
            {"response": {}, "check": {"status": "partial", "verified_claim": "The instrument weighs two kilos.",
                                       "detail": "Weighed."}}],
                "rechecks": [{"attempt": 1, "check": supported, "revision": 0}, {"attempt": 1, "check": rejected, "revision": 0}]}
        pair = [(Path("source/state.json"), peer)]

        for query in ("Test the alias collision", "Prove distinct residues"):
            lead, = related_findings(pair, query)
            self.assertEqual((lead["kind"], lead["attempt"], lead["recheck"]), ("withdrawn_finding", 1, 2))
            self.assertEqual(lead["prior_claim"], rejected["detail"])
            self.assertEqual(lead["evidence"]["status"], "unresolved")
            self.assertEqual(lead["sources"], [])
            self.assertNotIn("distinct labels", str(lead))
        self.assertEqual(related_findings(pair, "Search for invalid dark current"), [])
        self.assertEqual(related_findings(pair, "Does unchecked-marker occur?"), [])

        for value in ({}, {"file": "unregistered"}, ["a" * 64]):
            rejected["evidence_sha256"] = value
            self.assertEqual(related_findings(pair, "Test the alias collision"), [])
        rejected["evidence_sha256"] = evidence
        peer["config"]["evidence_files"] = []
        self.assertEqual(related_findings(pair, "Test the alias collision"), [])
        peer["config"]["evidence_files"] = ["measurements.json"]
        self.assertEqual(related_findings(pair, "Collision at Greenland"), [])
        original = supported["verified_claim"]
        supported["verified_claim"] = " "
        self.assertEqual(related_findings(pair, "Test the alias collision"), [])
        supported["verified_claim"] = original

        peer["rechecks"].append({"attempt": 1, "check": supported, "revision": 0})
        self.assertEqual(related_findings(pair, "Test the alias collision"), [])
        current, = related_findings(pair, "Prove distinct residues")
        self.assertNotIn("kind", current)
        self.assertEqual(current["prior_claim"], supported["verified_claim"])

    def test_search_matches_whole_casefolded_terms_across_underscores(self):
        def peer(finding):
            return {"objective": "Study an operator", "history": [
                {"response": {}, "check": {"status": "partial", "detail": finding}},
            ]}

        pairs = [
            (Path("matching"), peer("Verified STRASSE_invariance")),
            (Path("substring"), peer("Verified Vorstrasse and invariances")),
        ]
        lead, = related_findings(pairs, "Prove the Straße invariance")
        self.assertEqual(lead["record"], "matching")
        self.assertEqual(related_findings(pairs, "Prove the"), [])
