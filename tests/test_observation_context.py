import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
LARGE = {"records": [f"r{i:05d}:" + "a" * 71 for i in range(600)], "tail": "LAST-🔥-é"}
SMALL = {"value": 3}


class ObservationContext(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.run = self.root / "run"
        (self.root / "output.py").write_text(
            "import json, sys\n"
            "from pathlib import Path\n"
            "kind = json.load(sys.stdin)['input'].get('kind', 'small')\n"
            "print(Path(kind + '.json').read_text())\n"
        )
        for name, data in (("small", SMALL), ("large", LARGE)):
            (self.root / f"{name}.json").write_text(json.dumps(data))
        self.config = self.root / "config.json"
        tool = {"argv": [sys.executable, "output.py"], "description": "Local fixture"}
        self.config.write_text(json.dumps({"capabilities": {"fixture": tool, "read_observation": tool}}))

    def run_cli(self, command, *args, input=None):
        proc = subprocess.run([sys.executable, ROOT / command, *args], input=input,
                              cwd=self.root, capture_output=True, text=True, timeout=10)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def engine(self, *args, input=None):
        return self.run_cli("xfactor.py", *args, input=input)

    def start(self, steps=20, learning="off"):
        self.engine("start", "Inspect the fixture", "--config", self.config, "--run", self.run,
                    "--steps", str(steps), "--learning", learning)

    def packet(self):
        return self.engine("next", self.run)

    def reply(self, name=None, query=None):
        reply = {"request_id": self.packet()["request_id"], "strategy": "Collect", "claim": "Inspect evidence"}
        if name is not None:
            reply["tool_call"] = {"name": name, "input": query}
        return reply

    def submit(self, name=None, query=None, **fields):
        return self.engine("submit", self.run, "-", input=json.dumps(dict(self.reply(name, query), **fields)))

    def history(self):
        return json.loads((self.run / "state.json").read_text())["history"]

    def test_native_summary_and_recovered_page_past_recent_horizon(self):
        self.start()
        self.submit("fixture", {"kind": "large"})
        self.submit("read_observation", {})
        packet = self.packet()
        large, small = (entry["check"] for entry in packet["previous"])
        self.assertTrue(large["observation_is_summary"])
        self.assertEqual(small["observation"], SMALL)
        self.assertLess(len(json.dumps(packet)), 6000)

        for _ in range(4):
            self.submit()
        packet = self.packet()
        catalog = packet["recorded_observations"]
        self.assertEqual(catalog["tool"], "read_observation_2")
        self.assertEqual(catalog["attempts"], [2, 1])
        self.assertEqual(packet["capabilities"]["read_observation"], "Local fixture")
        reply = self.reply(catalog["tool"], {"attempt": 1, "page": large["observation"]["pages"]})
        # Replay a saved submission without asking a model or running the original tool again.
        (self.run / "response.json").write_text(json.dumps(reply))
        (self.root / "output.py").unlink()
        packet = self.engine("drive", self.run)
        check = packet["previous"][-1]["check"]
        text = json.dumps(LARGE, separators=(",", ":"))
        self.assertEqual(check["observation"]["json_text"], text[(large["observation"]["pages"] - 1) * 4096:])
        self.assertEqual(check["status"], "unresolved")
        self.assertEqual(self.history()[0]["check"]["observation"], LARGE)
        self.assertEqual(self.engine("submit", self.run, "-", input=json.dumps(reply)), check)

        self.submit()
        packet = self.packet()
        self.assertNotIn("observation", packet["previous"][-2]["check"])
        self.assertEqual(packet["recorded_observations"]["attempts"], [2, 1])
        replay = self.submit(catalog["tool"], {"attempt": 7, "page": 1})
        self.assertEqual(replay["detail"], "no original tool observation at that attempt")
        invalid = self.submit(catalog["tool"], {"attempt": 1, "page": 1, "path": "/etc/hosts"})
        self.assertEqual(invalid["status"], "unresolved")
        self.assertNotIn("observation", invalid)
        self.assertEqual(len(self.history()), 10)

    def test_catalog_pages_cover_older_original_observations(self):
        self.start()
        for _ in range(9):
            self.submit("fixture", {})
        tool = self.packet()["recorded_observations"]
        self.assertEqual(tool["attempts"], list(range(9, 1, -1)))
        self.assertEqual(tool["catalog_pages"], 2)
        earlier = self.submit(tool["tool"], {"catalog_page": 2})
        self.assertEqual(earlier["observation"]["attempts"], [1])
        invalid = self.submit(tool["tool"], {"catalog_page": 3})
        self.assertEqual(invalid["detail"], "observation catalog page out of range")
        self.assertEqual(self.packet()["recorded_observations"], tool)

    def test_direct_model_can_request_then_use_reading(self):
        (self.root / "model.py").write_text(
            "import json, sys\n"
            "packet = json.loads(sys.stdin.read().split('\\n\\n', 1)[1])\n"
            "answer = dict(strategy='Collect', claim='Inspect evidence')\n"
            "previous = packet['previous']\n"
            "if not previous:\n"
            "    answer['tool_call'] = dict(name='fixture', input={'kind': 'large'})\n"
            "elif len(previous) == 1:\n"
            "    summary = previous[0]['check']['observation']\n"
            "    tool = packet['recorded_observations']['tool']\n"
            "    answer['tool_call'] = dict(name=tool, input={'attempt': 1, 'page': summary['pages']})\n"
            "else:\n"
            "    assert 'LAST-' in previous[-1]['check']['observation']['json_text']\n"
            "    answer['claim'] = 'Saw the recorded tail'\n"
            "print(json.dumps(answer))\n"
        )
        result = self.run_cli("research", "Inspect the fixture", "--config", self.config,
                              "--run", self.run, "--steps", "3", "--model", sys.executable, "model.py")
        self.assertEqual(result["status"], "exhausted")
        self.assertEqual(result["latest"]["detail"], "No independent verifier configured")
        self.assertEqual(self.history()[-1]["response"]["claim"], "Saw the recorded tail")

    def test_fresh_stdio_model_recovers_a_failed_route_and_rejected_certificate(self):
        witness = {"coefficients": [1, -2, 1], "case": "β"}
        checker = self.root / "check.py"
        script = (
            "import json, sys\n"
            "response = json.load(sys.stdin)['response']\n"
            "expected = {}\n"
            "if expected is not None and response.get('certificate') == expected:\n"
            "    print(json.dumps(dict(status='verified', detail='Original checker diagnostic',\n"
            "                          verified_claim='Superseded old statement', private_note='PRIVATE')))\n"
            "else:\n"
            "    print(json.dumps(dict(status='unresolved', detail='Rejected by the exact witness checker')))\n"
        )
        checker.write_text(script.format(repr(witness)), encoding="utf-8")
        (self.root / "fresh_model.py").write_text(
            "import json, sys\n"
            "packet = json.load(sys.stdin)\n"
            "answer = dict(request_id=packet['request_id'], strategy='Recover', claim='Inspect the record')\n"
            "tool = packet['recorded_attempts']['tool']\n"
            "assert tool in packet['capabilities']\n"
            "observation = packet['previous'][-1]['check'].get('observation', {})\n"
            "remaining = packet['remaining']\n"
            "if remaining == 5:\n"
            "    assert 'CAFÉ saddle route' not in str(packet) and 'Superseded old statement' not in str(packet)\n"
            "    query = dict(records_page=1, search='cafe\\u0301 decomposition')\n"
            "elif remaining == 4:\n"
            "    assert [item['attempt'] for item in observation['records']] == [2]\n"
            "    query = dict(attempt=observation['records'][0]['attempt'], page=1, record='attempt')\n"
            "elif remaining == 3:\n"
            "    record = json.loads(observation['json_text'])\n"
            "    assert record['strategy'] == 'CAFÉ saddle route'\n"
            "    assert record['next_action'] == 'Use an independent decomposition'\n"
            "    assert record['effective_check']['status'] == 'unresolved'\n"
            "    query = dict(records_page=1, search='rejected exact witness checker recoverable')\n"
            "elif remaining == 2:\n"
            "    assert [item['attempt'] for item in observation['records']] == [1]\n"
            "    assert observation['records'][0]['recorded_status'] == 'unresolved'\n"
            "    query = dict(attempt=observation['records'][0]['attempt'], page=1, record='certificate')\n"
            "else:\n"
            f"    assert json.loads(observation['json_text']) == {witness!r}\n"
            "    assert observation['recorded_check'] == dict(status='verified', verifier_scope='claim',\n"
            "                                                 verified_claim='Superseded old statement')\n"
            "    assert observation['effective_check'] == dict(status='unresolved',\n"
            "                                                  detail='Rejected by the exact witness checker')\n"
            "    assert 'PRIVATE' not in str(observation)\n"
            "    answer['claim'] = 'Recovered the original witness and the failed route'\n"
            "    query = None\n"
            "if query is not None:\n"
            "    answer['tool_call'] = dict(name=tool, input=query)\n"
            "print(json.dumps(answer))\n",
            encoding="utf-8",
        )
        self.config.write_text(json.dumps(dict(model=[sys.executable, "fresh_model.py"],
                                               verifier=[sys.executable, "check.py"], verifier_scope="claim",
                                               evidence_files=["check.py"], memory=False)))
        self.start(steps=28)
        self.assertEqual(self.submit(strategy="Recoverable witness route", certificate=witness,
                                     sources=[{"url": "https://example.net", "proposal": "PRIVATE"}],
                                     proposal={"notes": "PRIVATE"}, learning_note="PRIVATE")["status"], "verified")
        checker.write_text(script.format(None), encoding="utf-8")
        self.assertEqual(self.engine("recheck", self.run)["status"], "unresolved")
        self.submit(strategy="CAFÉ saddle route", next_action="Use an independent decomposition")
        for _ in range(4):
            self.submit()
        packet = self.packet()
        self.assertEqual(packet["earlier"][0]["attempt"], 1)
        self.assertEqual(packet["earlier"][0]["historical_status"], "unresolved")
        self.assertNotIn("Superseded old statement", str(packet))
        for _ in range(17):
            self.submit()
        outcome = self.engine("drive", self.run)
        self.assertEqual(outcome["completed"], 28)
        self.assertEqual(self.history()[-1]["response"]["claim"], "Recovered the original witness and the failed route")

    def test_record_catalog_and_exact_unicode_pages(self):
        self.start()
        certificate = {"κ": [False, 0, "α🔥" * 440, "é-tail"]}
        self.submit(certificate=certificate)
        for _ in range(8):
            self.submit()
        tool = self.packet()["recorded_attempts"]["tool"]
        self.assertEqual(tool, "read_observation_2")
        first = self.submit(tool, {"records_page": 1})["observation"]
        second = self.submit(tool, {"records_page": 2})["observation"]
        self.assertEqual([item["attempt"] for item in first["records"]], list(range(9, 1, -1)))
        self.assertEqual([item["attempt"] for item in second["records"]], [1])
        self.assertTrue(second["records"][0]["has_certificate"])
        query = {"attempt": 1, "page": 1, "record": "certificate"}
        reply = self.reply(tool, query)
        (self.run / "response.json").write_text(json.dumps(reply))
        check = self.engine("drive", self.run)["previous"][-1]["check"]
        self.assertEqual(self.engine("submit", self.run, "-", input=json.dumps(reply)), check)
        first = check["observation"]
        self.assertGreater(first["pages"], 1)
        self.assertEqual(first["effective_check"], {"status": "unresolved", "detail": "No independent verifier configured"})
        self.assertNotIn("recorded_check", first)
        parts = [first]
        for page in range(2, first["pages"] + 1):
            part = self.submit(tool, dict(query, page=page))["observation"]
            self.assertNotIn("effective_check", part)
            self.assertNotIn("recorded_check", part)
            parts.append(part)
        self.assertTrue(all(len(part["json_text"]) <= 4096 for part in parts))
        payload = "".join(part["json_text"] for part in parts)
        self.assertEqual(json.loads(payload), certificate)
        self.assertEqual({part["sha256"] for part in parts}, {hashlib.sha256(payload.encode("ascii")).hexdigest()})
        for malformed in ({"records_page": False}, {"records_page": 1, "search": "κ" * 161},
                          {"records_page": 1, "path": ".learner-practice/receipt.json"},
                          dict(query, attempt=10), dict(query, page=0), dict(query, record="receipt.json")):
            with self.subTest(malformed=malformed):
                result = self.submit(tool, malformed)
                self.assertEqual(result["status"], "unresolved")
                self.assertNotIn("observation", result)

    def test_fresh_portable_packet_can_locate_the_first_certificate(self):
        self.config.write_text("{}")
        self.start()
        self.assertNotIn("recorded_attempts", self.packet())
        self.submit(strategy="A finite construction", certificate=False)
        waiting = self.run_cli("research", "--resume", self.run)
        self.assertNotIn("recorded_observations", waiting)
        self.assertEqual(waiting["previous"][0]["strategy"], "A finite construction")
        archive = waiting["recorded_attempts"]
        self.assertEqual(archive["latest_attempt"], 1)
        result = self.submit(archive["tool"], {"attempt": archive["latest_attempt"], "page": 1, "record": "certificate"})
        self.assertIs(json.loads(result["observation"]["json_text"]), False)
        self.assertEqual(self.packet()["recorded_attempts"], archive)

    def test_long_conditional_premises_page_with_the_correct_recheck_after_drift(self):
        schedule = self.root / "schedule"
        schedule.write_text("winter")
        (self.root / "check.py").write_text(
            "import json\nfrom pathlib import Path\n"
            "print(json.dumps(dict(status='conditional', detail='Route measured.', "
            "verified_claim='The crossing is feasible.', assumptions=['x' * 4300 + Path('schedule').read_text()])))\n")
        self.config.write_text(json.dumps(dict(verifier=[sys.executable, "check.py"], evidence_files=["schedule"])))
        self.start()
        self.submit(certificate=1)
        schedule.write_text("spring")
        self.engine("recheck", self.run, "--attempt", "1")
        tool = self.packet()["recorded_attempts"]["tool"]
        first = self.submit(tool, {"attempt": 1, "page": 1, "record": "certificate"})["observation"]
        for key, season in (("recorded_check", "winter"), ("effective_check", "spring")):
            summary = first[key]
            serialized = json.dumps(["x" * 4300 + season], separators=(",", ":"))
            self.assertEqual(summary["assumptions_preview"], serialized[:1000])
            self.assertEqual(summary["assumptions_sha256"], hashlib.sha256(serialized.encode()).hexdigest())
        schedule.write_text("summer")
        def read(page):
            return self.submit(tool, {"attempt": 1, "page": page, "record": "attempt"})["observation"]
        parts = [read(1)]
        parts.extend(read(page) for page in range(2, parts[0]["pages"] + 1))
        record = json.loads("".join(part["json_text"] for part in parts))
        self.assertEqual(record["recorded_check"]["assumptions"], ["x" * 4300 + "winter"])
        self.assertEqual(record["last_recorded_check"]["assumptions"], ["x" * 4300 + "spring"])
        self.assertEqual(record["effective_check"]["status"], "unresolved")

    def test_record_detail_uses_the_evidence_of_its_own_checker_revision(self):
        evidence = self.root / "meter.json"
        evidence.write_text("{}")
        explanation = "Bound from meter" + " Ω" * 300
        verdict = json.dumps({"status": "partial", "detail": explanation})
        (self.root / "partial.py").write_text(f"print({verdict!r})\n")
        self.config.write_text(json.dumps(dict(verifier=[sys.executable, "partial.py"], evidence_files=["meter.json"])))
        self.start()
        self.submit(certificate=4)
        self.submit(certificate=7)
        self.config.write_text("{}")
        self.engine("equip", self.run, "--config", self.config)
        recent = self.run_cli("research", "--resume", self.run)["previous"][0]
        self.assertEqual(recent["historical_check"]["status"], "partial")
        receipt = self.engine("status", self.run, "--attempt", "1")
        self.assertEqual(receipt["evidence_status"], "superseded")
        self.assertEqual(receipt["effective_check"], recent["check"])
        original = json.loads((self.run / "state.json").read_text())["history"][0]["response"]
        response_file = self.root / "repeat.json"
        response_file.write_text(json.dumps(original))
        self.assertEqual(self.engine("submit", self.run, response_file), recent["check"])
        for _ in range(4):
            self.submit()
        packet = self.packet()
        tool = packet["recorded_attempts"]["tool"]
        self.assertEqual(packet["earlier_evidence_to_revalidate"], [
            {"attempt": 1, "finding": explanation, "historical_status": "partial"},
        ])
        query = {"attempt": 1, "page": 1, "record": "certificate"}
        before = self.submit(tool, query)["observation"]
        self.assertEqual(before["effective_check"]["status"], "unresolved")
        self.assertIn("selected verifier", before["effective_check"]["detail"])
        self.assertEqual(before["recorded_check"]["status"], "partial")
        evidence.write_text('{"changed":true}')
        changed = self.submit(tool, query)["observation"]
        self.assertEqual(changed["effective_check"]["status"], "unresolved")
        self.assertTrue(changed["effective_check"]["needs_recheck"])
        self.assertEqual(changed["recorded_check"]["status"], "partial")
        self.assertTrue(changed["recorded_check"]["detail_is_preview"])
        self.assertEqual(changed["recorded_check"]["detail"], explanation[:512])
        self.assertEqual(changed["json_text"], before["json_text"])
        evidence.unlink()
        catalog = self.submit(tool, {"records_page": 1, "search": "bound from meter"})["observation"]
        self.assertEqual([(item["attempt"], item["recorded_status"]) for item in catalog["records"]], [(1, "partial")])
        item = self.submit(tool, {"attempt": 1, "page": 1, "record": "attempt"})["observation"]
        record = json.loads(item["json_text"])
        self.assertEqual(record["recorded_check"]["status"], "partial")
        self.assertEqual(record["effective_check"]["status"], "unresolved")
        self.assertTrue(record["effective_check"]["needs_recheck"])
        self.assertIn("meter.json", record["effective_check"]["detail"])


if __name__ == "__main__":
    unittest.main()
