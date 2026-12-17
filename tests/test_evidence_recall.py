"""Use real input bytes and checker responses, including withdrawals across groups."""
from copy import deepcopy
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import xfactor
from integrations import lineage
from integrations.prior_findings import related_findings


class EvidenceRecall(unittest.TestCase):
    def setUp(self):
        self.disk = tempfile.TemporaryDirectory()
        self.addCleanup(self.disk.cleanup)
        self.root = Path(self.disk.name).resolve()
        self.inputs = ("scope.py", "pulse", "offset")
        for name in self.inputs:
            (self.root/name).write_bytes(name.encode())
        self.cfg = {"evidence_files":["scope.py"], "verifier":["scope.py"],
                    "evidence_groups":{p:[p] for p in self.inputs[1:]}}
        self.entry = dict(request_id="r-1", certificate={"evidence_group":"pulse", "frequency":3},
                          claim="unverified proposal", sources=["unverified source"])
        self.check = dict(status="unresolved", detail="Pulse phase collides at the fourth clock cycle.",
                          evidence_sha256=self.pins())
        self.peer = dict(cwd=str(self.root), objective="Calibrate a pulse clock.", config=self.cfg,
                         history=[dict(response=self.entry, check=self.check)])
        self.query = "Calibrate pulse clock phase collision."

    def pins(self, group="pulse"):
        return {name:hashlib.sha256((self.root/name).read_bytes()).hexdigest()
                for name in ("scope.py",group)}

    def recall(self, *, external=False):
        peer = dict(self.peer, _external_knowledge=external)
        return related_findings([(self.root/"state.json",peer)], self.query,
                                attempt_receipt=xfactor.attempt_receipt)

    def test_retrieve_selected_diagnostic_without_stale_or_unchecked_material(self):
        (self.root/"offset").write_text("changed calibration")
        row, = self.recall()
        self.assertEqual(row["kind"], "candidate_diagnostic")
        self.assertEqual(row["prior_claim"], self.check["detail"])
        self.assertEqual(row["evidence"]["status"], "unresolved")
        self.assertNotIn("unverified", str(row))
        self.assertFalse(self.recall(external=True))
        (self.root/"pulse").write_text("different waveform")
        self.assertFalse(self.recall())

    def test_withdrawn_group_never_revives_the_old_answer(self):
        original = dict(self.check, status="partial", verified_claim="A clock has distinct pulse phases.")
        self.peer["history"][0]["check"] = original
        (self.root/"pulse").write_text("new waveform")
        self.peer["rechecks"] = [dict(attempt=1, revision=0, check=dict(self.check,evidence_sha256=self.pins()))]
        row, = self.recall()
        self.assertEqual((row["kind"], row["recheck"], row["request_id"]), ("withdrawn_finding", 1, "r-1"))
        self.assertNotIn("distinct", str(row))
        (self.root/"scope.py").write_text("new checker")
        self.assertFalse(self.recall())

    def test_restored_claim_names_the_latest_check_after_a_withdrawal(self):
        original = dict(self.check, status="partial", verified_claim="Old pulse phase range 53.")
        self.peer["history"][0]["check"] = original
        new = dict(original, verified_claim="Corrected pulse phase range 61.")
        self.peer["rechecks"] = [dict(attempt=1, revision=0, check=r)
                                for r in (self.check, new, deepcopy(new))]
        receipt = xfactor.attempt_receipt(self.peer, 1)
        trace, = lineage.rows(self.peer)
        for reading in (receipt, trace, *self.recall(), *self.recall(external=True)):
            with self.subTest(keys=tuple(reading)):
                self.assertEqual(reading.get("recheck"), 3)
                self.assertEqual(reading.get("request_id"), "r-1")
        lead, = self.recall()
        self.assertEqual(lead["evidence"]["status"], "unresolved")
        self.assertEqual(lead["prior_claim"], new["verified_claim"])
        self.assertNotIn("range 53", str(lead))
        self.assertNotIn("certificate", lead)
        (self.root/"pulse").write_text("new waveform")
        self.assertFalse(self.recall())
        self.assertEqual(xfactor.attempt_receipt(self.peer, 1)["evidence_status"], "stale")
        self.assertEqual(xfactor.attempt_receipt(self.peer, 1).get("recheck"), 3)

    def test_registered_controls_bind_all_groups(self):
        self.cfg["verifier_controls"] = [{"test":"dummy"}]
        self.assertFalse(self.recall())
        self.check["evidence_sha256"].update(self.pins("offset"))
        self.assertEqual(self.recall()[0]["kind"], "candidate_diagnostic")
        (self.root/"offset").write_text("different control")
        self.assertFalse(self.recall())

    def test_invalid_group_does_not_stop_recall_of_other_peers(self):
        other = deepcopy(self.peer)
        other["history"][0]["response"]["certificate"]["evidence_group"] = "absent"
        other["history"][0]["check"]["status"] = "partial"
        peers = [(self.root/"bad",other),(self.root/"good",self.peer)]
        row, = related_findings(peers, self.query, attempt_receipt=xfactor.attempt_receipt)
        self.assertEqual(row["record"], str(self.root/"good"))

    def test_which_measurement_is_visible_has_priority_over_the_common_goal(self):
        self.peer["objective"] = "Test the range and histogram count for channels 0 and 1."
        self.query = "What was the range for channel 0?"
        for index, group in enumerate(("pulse","offset")):
            rec = dict(self.entry, request_id=f"t{index}", certificate={"evidence_group":group})
            check = dict(self.check, status="partial", verified_claim=f"Channel {index} has range [2, 19].",
                         evidence_sha256=self.pins(group))
            self.peer["history"][index:] = [dict(check=check, response=rec)]
        for order in (self.peer["history"], self.peer["history"][::-1]):
            self.peer["history"] = order
            self.assertEqual(self.recall()[0]["prior_claim"], "Channel 0 has range [2, 19].")

    def test_direct_measurement_outranks_an_identical_premise(self):
        self.peer["objective"] = "Estimate the two pulse bands of sensor 0 and sensor 1."
        self.query = "What is the upper limit for sensor 0?"
        direct = "Sensor 0 has upper limit 7."
        self.check.update(status="partial", verified_claim=direct)
        child = dict(self.entry, request_id="r-2")
        shared = dict(self.check, status="conditional", verified_claim="The shared limit is 6.",
                      assumptions=[direct, "Sensor 1 has upper limit 6."])
        self.peer["history"].append(dict(response=child, check=shared))
        self.assertEqual(self.recall()[0]["prior_claim"], direct)
        self.query = "What is the shared limit for sensor 0 and sensor 1?"
        self.assertEqual(self.recall()[0]["attempt"], 2)

    def test_note_selects_the_right_scoped_measurement_without_extending_the_subject(self):
        self.peer["objective"] = "Measure pulse clock offset under two loads."
        entries = self.peer["history"]
        self.check.update(status="conditional", verified_claim="Pulse clock offset fell by one.",
                          assumptions=["Only with the small load."])
        other = deepcopy(entries[0])
        other["response"]["request_id"] = "r-2"
        other["check"].update(verified_claim="Pulse clock offset was constant.",
                              assumptions=["Only with the large load."])
        entries.append(other)
        note = (1, "Use the small load.")
        found = related_findings([(self.root, self.peer)], "What was the pulse clock offset?",
                                 context_note=note, attempt_receipt=xfactor.attempt_receipt)
        self.assertEqual((found[0]["attempt"], found[0]["context_note"]), (1, 1))
        self.query = "Compare the small and large load pulse clock offsets."
        self.assertEqual({r["attempt"] for r in self.recall()}, {1, 2})
        self.assertFalse(related_findings([(self.root, self.peer)], "How many loads left the depot on time?",
                                          context_note=note, attempt_receipt=xfactor.attempt_receipt))

    def test_filename_changes_do_not_pick_different_scientific_evidence(self):
        records = []
        for value in [8, 9, 12, 15]:
            peer = deepcopy(self.peer)
            peer["history"][0]["check"].update(status="partial", verified_claim=f"Pulse offset was {value}.")
            records.append(peer)

        def get(peers):
            pairs = [(self.root / str(i), p) for i, p in enumerate(peers)]
            return [r["prior_claim"] for r in related_findings(
                pairs, "What was the pulse offset?", attempt_receipt=xfactor.attempt_receipt)]

        self.assertEqual(len(get(records)), 3)
        self.assertEqual(get(records), get(reversed(records)))

    def test_consequence_warning_contains_no_retired_values(self):
        self.peer["objective"] = "Calibrate the pulse clock and calculate offset storage."
        self.query = "What offset is needed for the pulse clock?"
        old = dict(self.check, status="partial", verified_claim="Pulse clock count is 412.")
        self.peer["history"][0]["check"] = old
        storage = dict(self.entry, request_id="r-2", certificate={"evidence_group":"offset"},
                       depends_on=[1])
        dep = dict(status="partial", verified_claim="Storage takes 3296 bytes.", detail="Word count.",
                   evidence_sha256=self.pins("offset"), dependency_sha256={"1":lineage.claim_digest(self.entry, old)})
        self.peer["history"].append(dict(response=storage,check=dep))
        (self.root/"pulse").write_text("the clock changed")
        self.peer["rechecks"] = [dict(attempt=1,revision=0,check=dict(self.check,evidence_sha256=self.pins()))]
        row, = self.recall()
        self.assertEqual(row["kind"], "withdrawn_finding")
        self.assertEqual(row["affected_attempts"], [2])
        self.assertNotIn("412.", str(row))
        self.assertNotIn("3296 bytes", str(row))
        self.assertNotIn("affected_attempts", self.recall(external=True)[0])
        self.peer["user_context"] = [{"after_attempt":2,"applies_to_attempt":2,"text":"Revisit storage."}]
        self.assertNotIn("affected_attempts", self.recall()[0])

    def test_stale_simple_record_and_unrelated_group(self):
        self.check.update(status="partial", verified_claim="Pulse clock drift is bounded.")
        with mock.patch.object(xfactor, "evidence_snapshot", side_effect=AssertionError):
            self.query = "Lattice family spectrum"
            self.assertFalse(self.recall())
        del self.cfg["evidence_groups"]
        self.cfg["evidence_files"].append("pulse")
        self.query = "What is the pulse clock drift?"
        self.assertEqual(self.recall()[0]["prior_claim"], self.check["verified_claim"])
        (self.root/"pulse").write_text("replacement")
        self.assertFalse(self.recall())
        with mock.patch.object(xfactor, "evidence_snapshot", side_effect=AssertionError):
            self.assertEqual(self.recall(external=True)[0]["evidence"]["status"],"unresolved")

    def test_trace_finds_specific_drift_without_rerunning(self):
        self.check.update(status="partial",verified_claim="Three phase offsets.")
        peer = dict(self.peer, steps=3)
        (self.root/"pulse").write_text("new waveform")
        with mock.patch.object(xfactor, "invoke", side_effect=AssertionError):
            row, = lineage.trace(peer)["findings"]
        self.assertEqual(row["state"],"stale")
        self.assertEqual(row["changed_inputs"],["pulse"])
        self.assertEqual(row["changed_input_count"],1)
        self.assertIn("changed",row["reason"])

    def test_shared_input_read_once_per_trace_and_never_across_traces(self):
        original = self.peer["history"][0]
        self.check.update(status="partial",verified_claim="Three offsets on the pulse input.")
        sibling = deepcopy(original)
        sibling["response"].update(request_id="r-2",certificate={"evidence_group":"offset"})
        sibling["check"].update(evidence_sha256=self.pins("offset"),verified_claim="Independent offset.")
        self.peer["history"].append(sibling)
        self.peer["steps"] = 4
        calls = []
        real = Path.open
        def log(path, *args, **kwargs):
            if path.parent==self.root:
                calls.append(path.name)
            return real(path,*args,**kwargs)
        with mock.patch.object(Path,"open",log):
            rows = lineage.trace(self.peer)["findings"]
        self.assertEqual([r["state"] for r in rows], ["current","current"])
        self.assertCountEqual(calls, self.inputs)
        (self.root/"scope.py").write_text("a replacement")
        self.assertEqual([r["state"] for r in lineage.trace(self.peer)["findings"]], ["stale","stale"])


if __name__=="__main__":
    unittest.main()
