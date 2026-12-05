import unittest

import test_handoff as fixtures


class HandoffFidelity(unittest.TestCase):
    def setUp(self):
        self.case = fixtures.Handoff()
        self.case.setUp()
        self.addCleanup(self.case.doCleanups)
        self.case.start("Determine the minimum of the recorded calibration readings.")

    def test_later_context_is_flagged_until_another_scientific_submission(self):
        case = self.case
        case.submit(5)
        initial = case.note()
        self.assertIn("Partial checker finding", initial)
        self.assertNotIn("after this submission", initial)

        # Both an innocuous note and an apparent correction need interpretation.
        for text in ("The instrument cabinet was blue.", "The gain sign may have been reversed."):
            case.cli("context", case.run, text)
            note = case.note()
            self.assertIn("working notes after this submission", note)
            self.assertIn("The minimum is at most 5.", note)
            self.assertNotIn(text, note)

        case.submit(3)
        note = case.note()
        self.assertIn("verified the original objective", note)
        self.assertNotIn("after this submission", note)

    def test_rechecking_an_old_certificate_does_not_consider_later_notes(self):
        case = self.case
        case.submit(5)
        case.cli("context", case.run, "Check whether the calibration labels were swapped.")
        case.data.write_text("[5, 7]")
        case.cli("recheck", case.run)
        note = case.note()
        self.assertIn("verified this submission against the registered inputs", note)
        self.assertIn("The minimum is 5.", note)
        self.assertIn("working notes after this submission", note)
        self.assertNotIn("verified the original objective", note)
        status = case.cli("status", case.run)
        self.assertEqual((status["status"], status["latest"]["status"]), ("active", "verified"))
        self.assertTrue(status["later_researcher_context"])
        case.submit(5)
        self.assertIn("verified the original objective", case.note())
