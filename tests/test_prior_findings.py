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
