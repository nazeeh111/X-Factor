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
        self.assertEqual((row["kind"], row["recheck"]), ("withdrawn_finding", 1))
        self.assertNotIn("distinct", str(row))
        (self.root/"scope.py").write_text("new checker")
        self.assertFalse(self.recall())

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
