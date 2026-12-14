"""Repeated conditions, comparisons and absent combinations in historical measurements."""
from hashlib import sha256
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import xfactor
from integrations.prior_findings import related_findings


def lookup(series, question, note=None):
    peers = []
    for title, readings in series:
        history = [dict(response={}, check=dict(status="partial", detail=r)) for r in readings]
        peers.append((Path(title) / "state.json", dict(objective=title, history=history)))
    answers = related_findings(peers, question, context_note=(1, note) if note else None)
    return [row["prior_claim"] for row in answers]


class MeasurementRecall(TestCase):
    places = [
        f"{place} district {period} season {kind} soil produced {2+i} tonnes."
        for i, (place, period, kind) in enumerate(product(("North", "South"), ("wet", "dry"), ("chalk", "peat")))
        if (place, period, kind) != ("North", "dry", "chalk")
    ]
    readings = [
        f"{site} station with {n} sensors recorded a voltage of {n + 4} V."
        for n in (2, 4, 6) for site in ("Orion", "Altair", "Draco")
        if (site, n) != ("Orion", 4)
    ]

    def agriculture(self, q, note=None):
        return lookup([("Audit county harvest by district, season and soil type", self.places)], q, note)

    def voltage(self, q, observations=None):
        return lookup([("Collect voltage at all stations", observations or self.readings)], q)

    def test_partial_matches_do_not_make_a_joint_measurement(self):
        self.assertEqual(self.agriculture("What did North district produce in dry season on chalk soil?"), [])
        self.assertEqual(self.agriculture("What did North district produce in wet season on chalk soil?"),
                         [self.places[0]])
        self.assertEqual(self.agriculture("What did North district produce in wet season?",
                                          "Check peat soil only"), [self.places[1]])
        self.assertEqual(self.agriculture("Harvest in North district on chalk soil?", "Dry season"), [])

    def test_an_unsupported_count_at_the_named_station(self):
        for rows in (self.readings, self.readings[::-1]):
            self.assertEqual(self.voltage("What voltage did Orion station report with four sensors?", rows), [])
            self.assertEqual(self.voltage("What was reported by Altair station with four sensors?", rows),
                             [self.readings[3]])

    def test_a_repeated_threshold_is_not_a_setting(self):
        for q in ("Did Altair exceed 6 V with four sensors?",
                  "Was Altair > 6 V with four sensors?",
                  "Was the reported voltage below 10 V at Altair station using four sensors?"):
            self.assertEqual(self.voltage(q), [self.readings[3]])

    def test_one_run_can_supply_both_conditions(self):
        q = "Compare readings at Altair with two and four sensors."
        for rows in (self.readings, self.readings[::-1]):
            self.assertEqual(set(self.voltage(q, rows)[:2]), {self.readings[1], self.readings[3]})

    def test_repeated_subject_can_locate_a_failed_calculation(self):
        with TemporaryDirectory() as tmp:
            evidence = Path(tmp) / "scan.csv"
            evidence.write_bytes(b"candidates")
            check = dict(status="unresolved",
                         detail="Delta block on the north receiver failed the width limit.",
                         evidence_sha256={evidence.name: sha256(evidence.read_bytes()).hexdigest()})
            response = dict(request_id="test", claim="unchecked assertion", certificate=9)
            record = dict(objective="Estimate Delta block energy.",
                          cwd=tmp, config=dict(evidence_files=[evidence.name], verifier=["verify"]),
                          history=[dict(response=response, check=check)])
            peer = [(Path(tmp) / "state.json", record)]
            q = "What was the problem with the north receiver on the Delta block?"
            item, = related_findings(peer, q, attempt_receipt=xfactor.attempt_receipt)
            self.assertEqual((item["kind"], item["prior_claim"]), ("candidate_diagnostic", check["detail"]))
            self.assertNotIn("unchecked assertion", str(item))
            evidence.write_bytes(b"revised")
            self.assertEqual(related_findings(peer, q, attempt_receipt=xfactor.attempt_receipt), [])
