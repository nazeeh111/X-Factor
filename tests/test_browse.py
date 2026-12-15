"""Resolve checked historical leads on demand without opening an investigation."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import xfactor
from integrations import prior_findings as findings

ROOT = Path(__file__).resolve().parents[1]


class Browse(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name).resolve()
        self.reader = self.project / "research-runs/reader"
        self.reader.mkdir(parents=True)
        self.origin = self.reader.parent / "lamp"
        self.origin.mkdir()
        self.data = self.origin / "meter.txt"
        self.data.write_text("calibration")
        self.pins = {"meter.txt": hashlib.sha256(self.data.read_bytes()).hexdigest()}
        self.history = []
        self.peer = dict(objective="Blue lamp", cwd=str(self.origin),
                         config=dict(verifier=["never-run"], evidence_files=["meter.txt"]),
                         history=self.history)
        self.state = dict(objective="Review the lamps", config=dict(knowledge="project"),
                          history=[], pending=dict(request_id="original"))
        self.add("Signal A is 62 units.", assumptions=dict(temperature="cold"))
        self.add("Signal B is 93 units.")

    def add(self, text, **kwargs):
        answer = dict(status="conditional" if "assumptions" in kwargs else "partial",
                      verified_claim=text, detail="Calibration at nominal gain.",
                      evidence_sha256=self.pins, **kwargs)
        self.history.append(dict(check=answer, response=dict(
            request_id=f"lamp-{len(self.history)+1}", claim="raw guess",
            certificate="raw certificate", sources=["experiment 4"])))

    def save(self):
        for folder, record in [(self.reader, self.state), (self.origin, self.peer)]:
            xfactor.save(folder / "state.json", record)

    def browse(self, **options):
        return findings.browse(xfactor.peer_records(self.reader, self.state, local_only=True),
                               xfactor.attempt_receipt, **options)

    def cli(self, *args):
        return json.loads(subprocess.check_output(
            [sys.executable, "-BS", ROOT / "research", "--recall", self.reader, *args],
            cwd=self.project, timeout=60))

    def test_select_without_mutation(self):
        self.save()
        def snapshot():
            return {p: p.read_bytes() for p in self.project.rglob("*") if p.is_file()}
        before = snapshot()
        listing = self.cli("--browse")
        self.assertEqual(listing, self.browse())
        self.assertEqual((listing["matches"], listing["status"]), (2, "unresolved"))
        first, second = listing["runs"][0]["findings"]
        self.assertEqual(first["assumptions"], dict(temperature="cold"))
        self.assertEqual(self.cli("--browse", "COLD blue")["runs"][0]["findings"][0], first)
        self.assertFalse(self.cli("hidden", "--browse")["matches"])
        picked = self.cli("--pick", second["ref"], first["ref"])
        self.assertEqual([p["attempt"] for p in picked], [2, 1])
        self.assertEqual(picked[1]["evidence"]["assumptions"], first["assumptions"])
        self.assertEqual(picked[0]["sources"], ["experiment 4"])
        self.assertNotIn("raw", json.dumps([listing, picked]))
        self.assertEqual(before, snapshot())

    def test_find_requires_whole_words_in_one_current_finding(self):
        self.add("Signal A_10 has Straße markings.", assumptions={"symbol": "π"})
        self.save()
        before = (self.reader / "state.json").read_bytes()
        result = self.cli("--find", "LAMP cold nominal signal 62")
        self.assertEqual(result["matches"], 1)
        first, = result["runs"][0]["findings"]
        self.assertEqual(first["attempt"], 1)
        self.assertEqual(self.cli("--pick", first["ref"])[0]["attempt"], 1)
        self.assertEqual(self.cli("π 10 strasse", "--find")["matches"], 1)
        for query in ("cold 93", "6", "raw", "experiment", "π 62", "signals"):
            self.assertEqual(self.browse(query=query, literal=True)["matches"], 0)
        for query in ("", "   ", "?!"):
            with self.assertRaises(ValueError):
                self.browse(query=query, literal=True)
        self.assertEqual(before, (self.reader / "state.json").read_bytes())
        self.data.write_text("drift")
        self.assertEqual(self.browse(query="62", literal=True)["matches"], 0)

    def test_exact_search_checks_only_potential_matches(self):
        self.save()
        calls = []
        def count(peer, n):
            calls.append(n)
            return xfactor.attempt_receipt(peer, n)
        def search():
            peers = xfactor.peer_records(self.reader, self.state, local_only=True)
            return findings.browse(peers, count, query="Cold 62", literal=True)
        self.assertEqual(search()["matches"], 1)
        self.assertEqual(calls, [1])
        self.data.write_text("revised")
        self.assertEqual(search()["matches"], 0)
        self.assertEqual(calls, [1, 1])

    def test_irrelevant_records_do_not_trigger_checks_and_match_is_never_sufficient(self):
        self.save()
        calls = []
        def observe(peer, number):
            calls.append(number)
            return xfactor.attempt_receipt(peer, number)

        def read(**options):
            return findings.browse(xfactor.peer_records(self.reader, self.state, local_only=True),
                                   observe, **options)

        first = read(query="Cold")["runs"][0]["findings"][0]
        self.assertEqual(calls, [1])
        self.assertEqual(read(pick=[first["ref"]])[0]["attempt"], 1)
        self.assertEqual(calls, [1, 1])
        self.data.write_text("recalibrated")
        with self.assertRaises(ValueError):
            read(pick=[first["ref"]])
        self.assertEqual(calls, [1, 1, 1])
        with self.assertRaises(ValueError):
            read(pick=["does-not-match"])
        self.assertEqual(calls, [1, 1, 1])

    def test_reordered_proof_or_withdrawal_cannot_substitute_for_current_match(self):
        self.save()
        self.peer["rechecks"] = [dict(attempt=i, revision=0, check=row["check"])
                                 for i,row in enumerate(self.history,1)]
        self.save()
        a,b = self.browse()["runs"][0]["findings"]
        steps = self.browse(pick=[b["ref"],a["ref"]])
        self.assertEqual([(s["attempt"],s["recheck"]) for s in steps], [(2,2),(1,1)])
        self.history[1]["response"]["certificate"] = {"method":"different"}
        self.save()
        with self.assertRaises(ValueError):
            self.browse(pick=[a["ref"],b["ref"]])
        self.peer["rechecks"].reverse()
        self.save()
        with self.assertRaises(ValueError):
            self.browse(pick=[a["ref"]])

    def test_find_is_paged_and_obeys_memory_settings(self):
        for i in range(9):
            self.add(f"Repeated result {i}.")
        self.save()
        last = self.cli("--page", "2", "--find", "REPEATED")
        self.assertEqual((last["matches"], last["pages"]), (9, 2))
        self.assertEqual(last["runs"][0]["findings"][0]["attempt"], 11)
        self.peer["config"]["knowledge"] = "isolated"
        self.save()
        self.assertEqual(self.cli("--find", "REPEATED")["matches"], 0)

    def test_isolated_python_launch_and_direct_read_agree(self):
        self.save()
        for command in [(ROOT / "research", "--recall"), (ROOT / "xfactor.py", "recall")]:
            output = subprocess.check_output(
                [sys.executable, "-IBS", *command, self.reader, "--browse", "Blue lamp"],
                cwd=self.project, timeout=60)
            self.assertEqual(json.loads(output), self.browse(query="Blue lamp"))

    def test_page_before_or_after_query_and_literal_double_dash(self):
        self.save()
        expected = self.browse(query="Blue lamp")
        self.assertEqual(self.cli("--page", "1", "--browse", "Blue lamp"), expected)
        self.assertEqual(self.cli("--browse", "Blue lamp", "--page", "1"), expected)
        self.assertEqual(self.cli("Blue lamp", "--browse", "--page", "1"), expected)
        self.assertEqual(self.cli("--browse", "--", "--lamp"), self.browse(query="--lamp"))

    def test_withdrawn_refuses_old_reference_and_old_statement(self):
        self.save()
        a, b = self.browse()["runs"][0]["findings"]
        self.peer["rechecks"] = [dict(attempt=1, revision=0, check=dict(
            status="unresolved", detail="Insufficient calibration.", evidence_sha256=self.pins))]
        self.save()
        with self.assertRaises(ValueError):
            self.browse(pick=[b["ref"], a["ref"]])
        now = self.browse()
        first = now["runs"][0]["findings"][0]
        self.assertEqual(first["kind"], "withdrawn_finding")
        original, = self.browse(pick=[first["ref"]])
        self.assertEqual((original["request_id"], original["recheck"]), ("lamp-1", 1))
        self.assertFalse(original["sources"])
        self.assertNotIn("Signal A", json.dumps([now, original]))
        self.data.write_text("different")
        self.assertEqual(self.browse()["runs"], [])
        with self.assertRaises(ValueError):
            self.browse(pick=[first["ref"]])

    def test_skip_private_disputed_and_unregistered_work(self):
        self.save()
        self.assertEqual(self.browse()["matches"], 2)
        for state in (self.peer, self.state):
            for flag in (dict(memory=False), dict(knowledge="isolated")):
                old = state["config"]
                state["config"] = dict(old, **flag)
                self.save()
                self.assertEqual(self.browse()["matches"], 0)
                state["config"] = old
        self.peer["user_context"] = [dict(text="Rethink.", applies_to_attempt=2, after_attempt=2)]
        self.save()
        self.assertEqual(self.browse()["matches"], 1)
        self.history[0]["check"].pop("evidence_sha256")
        self.save()
        self.assertEqual(self.browse()["matches"], 0)

    def test_no_external_file_access(self):
        def unexpected(*args):
            raise AssertionError("Read external evidence")
        source = self.origin / "state.json"
        self.peer["_external_knowledge"] = True
        rows = findings.browse([(source, self.peer)], unexpected)
        self.assertEqual(rows["matches"], 0)

    def test_long_conditions_and_context_kept_separate_from_a_result(self):
        self.add("Covered " + "x" * 900, assumptions={"domain": "a" * 1200})
        self.save()
        third = self.browse()["runs"][0]["findings"][2]
        self.assertTrue(third["preview"])
        self.assertIn("assumptions_sha256", third)
        self.assertNotIn("assumptions", third)
        before = third["ref"]
        self.history[2]["check"]["verified_claim"] += " subject to exclusion"
        self.save()
        after = self.browse()["runs"][0]["findings"][2]
        self.assertEqual(third["text"], after["text"])
        self.assertNotEqual(before, after["ref"])
        with self.assertRaises(ValueError):
            self.browse(pick=[before])

    def test_ranked_alternatives_keep_their_order_across_pages(self):
        self.add("Blue lamp below threshold.")
        self.add("Blue lamp above threshold.")
        for i in range(12):
            self.add(f"Blue control sample {i}.")
        self.save()
        page = self.cli("--browse", "Which blue lamp was above threshold?")
        self.assertEqual(page["pages"], 2)
        first = page["runs"][0]["findings"][0]
        self.assertEqual(first["attempt"], 4)
        self.assertEqual(first["kind"], "partial")
        second = self.cli("--browse", "Which blue lamp was above threshold?", "--page", "2")
        ids = [row["ref"] for p in (page, second) for g in p["runs"] for row in g["findings"]]
        self.assertEqual(len(set(ids)), 16)
        self.assertEqual(len(ids), 16)

    def test_stable_pages_and_errors(self):
        for n in range(23):
            self.add("Reading number " + str(n))
        self.save()
        first = self.browse()
        self.assertEqual(first["pages"], 2)
        page = self.browse(page=2)
        last, = page["runs"][0]["findings"]
        self.assertEqual(last["attempt"], 25)
        for arg in [dict(page=0), dict(page=3), dict(pick=["absent"]), dict(pick=[]),
                    dict(pick=list("abcd")), dict(pick=["x", "x"]), dict(query="x", pick=["z"])]:
            with self.assertRaises(ValueError):
                self.browse(**arg)
