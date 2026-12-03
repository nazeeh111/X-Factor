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

    def start(self):
        self.engine("start", "Inspect the fixture", "--config", self.config, "--run", self.run, "--steps", "20")

    def packet(self):
        return self.engine("next", self.run)

    def reply(self, name=None, query=None):
        reply = {"request_id": self.packet()["request_id"], "strategy": "Collect", "claim": "Inspect evidence"}
        if name is not None:
            reply["tool_call"] = {"name": name, "input": query}
        return reply

    def submit(self, name=None, query=None):
        return self.engine("submit", self.run, "-", input=json.dumps(self.reply(name, query)))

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


if __name__ == "__main__":
    unittest.main()
