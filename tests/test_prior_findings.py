import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import xfactor
from integrations.prior_findings import related_findings


class PriorFindings(unittest.TestCase):
    def test_local_same_finding_preserves_incompatible_full_and_preview_assumptions(self):
        def attempt(conditions):
            return {"response": {}, "check": {"status": "conditional", "detail": "The lattice bound is three.",
                                               "assumptions": conditions}}
        first = ["x" * 1200 + "A"]
        second = ["x" * 1200 + "B"]
        peer = {"objective": "Lattice problem", "history": [attempt(first), attempt(second), attempt(["x > 0"])]}
        leads = related_findings([(Path("local/state.json"), peer)], "Lattice bound")
        self.assertEqual(len(leads), 3)
        evidence = {row["attempt"]: row["evidence"] for row in leads}
        self.assertEqual(evidence[3]["assumptions"], ["x > 0"])
        self.assertEqual(evidence[1]["assumptions_preview"], evidence[2]["assumptions_preview"])
        self.assertLessEqual(len(evidence[1]["assumptions_preview"]), 1000)
        self.assertNotEqual(evidence[1]["assumptions_sha256"], evidence[2]["assumptions_sha256"])

    def test_identical_structured_assumptions_can_have_different_checker_qualifications(self):
        peer = {"objective": "Freight crossing", "history": []}
        for permit in ("voucher", "standard"):
            peer["history"].append({"response": {}, "check": {"status": "conditional", "verified_claim": "Feasible.",
                "detail": "x" * 520 + permit, "assumptions": {"currency": "credits"}}})
        rows = related_findings([(Path("local/state.json"), peer)], "Freight crossing")
        self.assertEqual({row["attempt"] for row in rows}, {1, 2})
        self.assertEqual(len({r["evidence"]["recorded_detail_sha256"] for r in rows}), 2)
        self.assertEqual({len(r["evidence"]["recorded_detail"]) for r in rows}, {512})

    def test_same_attempt_companion_in_either_order_after_distinct_peers(self):
        def attempt(claim):
            return {"response": {}, "check": {"status": "partial", "detail": claim}}

        construction = "A Toeplitz construction has unit determinant."
        exclusion = "Boundary enumeration excludes smaller witnesses."
        source = Path("lattice/state.json")
        peer = {"objective": "Investigate lattice bounds", "history": [
            attempt("An older Toeplitz construction used another basis."), attempt(construction)]}
        other = {"objective": "Another lattice", "history": [attempt("A lattice exists.")]}
        pairs = [(source, peer)]

        def supplementary(path, peer, query):
            if path == source and "boundary" in query:
                yield {"boundary", "enumeration", "excludes"} & query, Path("supplement.json"), {
                    "attempt": 2, "response": {"request_id": "r-2"}, "scope": "supplementary claim",
                    "check": {"status": "verified", "verified_claim": exclusion}}

        def leads(query):
            return [lead["prior_claim"] for lead in related_findings(pairs, query, supplementary)]

        query = "lattice construction unit determinant boundary"
        self.assertEqual(leads(query), [construction, exclusion])
        self.assertEqual(leads("lattice determinant boundary enumeration excludes"), [exclusion, construction])
        self.assertEqual(leads("boundary enumeration excludes octagons"), [exclusion])
        self.assertEqual(leads("older construction used basis boundary"), [peer["history"][0]["check"]["detail"]])
        pairs.append((Path("other/state.json"), other))
        self.assertEqual(leads(query), [construction, "A lattice exists.", exclusion])
        pairs.append((Path("third/state.json"), dict(other, history=[attempt("Third lattice.")])))
        self.assertEqual(leads(query), [construction, "Third lattice.", "A lattice exists."])
        pairs.pop()
        pairs.pop()
        exclusion = construction.swapcase() + "  "
        self.assertEqual(leads(query), [construction])

    def test_rejection_requires_current_registered_certificate_and_scoped_detail_match(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "state.json"
            evidence = path.with_name("checker.py")
            evidence.write_text("checker version 1")
            check = {"status": "unresolved", "detail": "Periodic seed failed parity normalization at the boundary.",
                     "evidence_sha256": {evidence.name: hashlib.sha256(evidence.read_bytes()).hexdigest()}}
            response = {"request_id": "r-1", "certificate": [0], "claim": "unchecked marker",
                        "sources": ["unchecked source"]}
            peer = {"objective": "Construct a Toeplitz sign witness", "cwd": temporary,
                    "config": {"evidence_files": [evidence.name], "verifier": ["checker.py"]}, "history": [
                        {"response": response, "check": check},
                        {"response": {}, "check": {"status": "partial", "detail": "Toeplitz scalar result."}}]}
            pairs = [(path, peer)]
            query = "Understand periodic seed parity normalization in the Toeplitz investigation."

            reader = {"objective": query, "config": {"live_research": True}}
            repeated = dict(peer, history=[peer["history"][0]] * 16)
            with mock.patch.object(xfactor, "peer_records", return_value=[(path, repeated)]):
                for expected in (True, False):
                    with mock.patch.object(xfactor, "evidence_snapshot", wraps=xfactor.evidence_snapshot) as snapshot:
                        self.assertEqual(bool(xfactor.context(path.parent / "reader", reader)), expected)
                        self.assertEqual(snapshot.call_count, 1)
                    evidence.write_text("changed since previous packet")
            evidence.write_text("checker version 1")

            def leads(question=query):
                return related_findings(pairs, question, attempt_receipt=xfactor.attempt_receipt)

            lead, = leads()
            self.assertEqual((lead["kind"], lead["prior_claim"], lead["record"], lead["attempt"], lead["request_id"]),
                             ("candidate_diagnostic", check["detail"], str(path), 1, "r-1"))
            self.assertEqual(lead["evidence"]["status"], "unresolved")
            self.assertEqual(lead["sources"], [])
            self.assertNotIn("unchecked", str(lead))
            self.assertEqual(leads("Periodic seed parity normalization in plant genomes"), [])
            genome = "Construct a periodic seed for genome alignment with parity normalization."
            self.assertFalse(any(item.get("kind") == "candidate_diagnostic" for item in leads(genome)))
            peer["objective"] = "Study periodic seed parity normalization for a Toeplitz witness."
            self.assertEqual(leads()[0]["kind"], "candidate_diagnostic")
            self.assertFalse(any(item.get("kind") == "candidate_diagnostic" for item in leads(genome)))
            # At equal direct relevance, the ordinary supported finding keeps precedence.
            scalar = peer["history"][1]["check"]
            scalar["detail"] = check["detail"]
            self.assertEqual(leads()[0]["attempt"], 2)
            scalar["detail"] = "Toeplitz scalar result."
            peer["objective"] = "Construct a Toeplitz sign witness"
            initial = dict(check, status="partial", detail="The candidate has the required dimension.")
            peer["history"][0]["check"] = initial
            peer["rechecks"] = [{"attempt": 1, "revision": 0, "check": check}]
            revised, = leads()
            self.assertEqual((revised["kind"], revised["recheck"], revised["prior_claim"]),
                             ("candidate_diagnostic", 1, check["detail"]))
            initial["verified_claim"] = "The sign entries have the required dimension."
            self.assertEqual(leads()[0]["kind"], "withdrawn_finding")
            peer.pop("rechecks")
            peer["history"][0]["check"] = check
            self.assertEqual(leads("Toeplitz candidate failed the parity test")[0]["prior_claim"], "Toeplitz scalar result.")
            self.assertEqual(leads("Does the Toeplitz unchecked marker recur?")[0]["prior_claim"], "Toeplitz scalar result.")
            peer["history"].pop()  # No later finding should cause the generic fallback to disclose this check.
            self.assertEqual(leads("Toeplitz candidate failed the parity test"), [])
            evidence.write_text("checker version 2")
            self.assertEqual(leads(), [])
            evidence.write_text("checker version 1")
            peer["config"]["evidence_files"] = []
            self.assertEqual(leads(), [])
            peer["config"]["evidence_files"] = [evidence.name]
            response["tool_call"] = {"name": "unrelated_tool"}
            self.assertEqual(leads(), [])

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
