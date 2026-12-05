import hashlib
import tempfile
import unittest
from pathlib import Path

import xfactor
from integrations.prior_findings import related_findings


class ContextDiagnostics(unittest.TestCase):
    def test_command_and_live_readers_use_checker_diagnostics_without_repeating_a_rejected_proposal(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp).resolve()
            peer = folder / "prior"
            peer.mkdir()
            data = peer / "input"
            data.write_text("instrument v1")
            finding = "The saturation hysteresis must be calibrated after restart."
            check = dict(status="unresolved", detail=finding,
                         evidence_sha256={"input": hashlib.sha256(data.read_bytes()).hexdigest()})
            response = dict(request_id="lab-1", certificate=3, sources=[], claim="Rejected proposal")
            xfactor.save(peer / "state.json", dict(
                id="prior", status="exhausted", cwd=str(peer), objective="Calibrate the sapphire resonator",
                config=dict(verifier=["checker"], evidence_files=["input"]), history=[dict(check=check, response=response)]))
            for changed in (False, True):
                if changed:
                    data.write_text("instrument v2")
                for config in ({}, {"verifier": ["checker"]}, {"live_research": True}):
                    reader = dict(objective="Assess the resonator response", config=config)
                    self.assertEqual(xfactor.context(folder / "reader", reader), [])
                    reader["user_context"] = [{"text": "Check saturation hysteresis after restart.", "after_attempt": 0}]
                    leads = xfactor.context(folder / "reader", reader)
                    self.assertEqual([row["prior_claim"] for row in leads], [] if changed else [finding])
                    if leads:
                        self.assertEqual(leads[0]["kind"], "candidate_diagnostic")
                        self.assertEqual(leads[0]["request_id"], "lab-1")

    def test_note_adds_one_current_subject_scoped_checker_observation(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            data = base / "input"
            data.write_text("registered")
            digest = hashlib.sha256(data.read_bytes()).hexdigest()
            question = "Assess the resonator response"
            note = "Check saturation hysteresis after restart."
            finding = "Offset saturation hysteresis exceeds six volts."
            check = {
                "status": "unresolved",
                "detail": finding,
                "assumptions": ["gain fixed at 2"],
                "evidence_sha256": {"input": digest},
            }
            response = {
                "request_id": "origin-1",
                "certificate": [2],
                "sources": ["unchecked"],
                "strategy": "private proposal",
                "claim": "private claim",
            }
            peer = {
                "cwd": tmp,
                "objective": "Calibrate the sapphire resonator",
                "config": {"evidence_files": ["input"], "verifier": ["reader"]},
                "history": [{"check": check, "response": response}],
            }
            noise = dict(peer, objective="Calibrate a wind turbine")
            peers = [(base / "unrelated", noise), (base / "origin", peer)]
            for n in range(4):
                peers.append(
                    (
                        base / str(n),
                        dict(
                            peer,
                            history=[
                                {
                                    "response": response,
                                    "check": {
                                        "status": "partial",
                                        "detail": f"Resonator response sample {n}",
                                    },
                                }
                            ],
                        ),
                    )
                )

            def fetch(context=None):
                return related_findings(
                    peers,
                    question,
                    attempt_receipt=xfactor.attempt_receipt,
                    context_note=(2, context) if context else None,
                )

            original = fetch()
            selected = fetch(note)
            self.assertEqual(selected[:2], original[:2])
            self.assertEqual(len(selected), 3)
            lead = selected[-1]
            self.assertEqual(
                [lead[key] for key in ("record", "attempt", "request_id", "context_note", "prior_claim")],
                [str(base / "origin"), 1, "origin-1", 2, finding],
            )
            self.assertEqual(lead["evidence"]["assumptions"], ["gain fixed at 2"])
            self.assertEqual(lead["evidence"]["status"], "unresolved")
            self.assertEqual(lead["sources"], [])
            self.assertNotIn("private", str(lead))
            for irrelevant in ("Use a wider font", "hysteresis", question):
                self.assertEqual(fetch(irrelevant), original)
            data.write_text("changed")
            self.assertEqual(fetch(note), original)
            data.write_text("registered")
            peer["_external_knowledge"] = True
            self.assertEqual(fetch(note), original)
            peer.pop("_external_knowledge")
            peer["user_context"] = [{"text": "new calibration", "after_attempt": 1}]
            self.assertEqual(fetch(note), original)


if __name__ == "__main__":
    unittest.main()
