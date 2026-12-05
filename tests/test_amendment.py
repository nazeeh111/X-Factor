import concurrent.futures
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import xfactor
from integrations import amendment

ROOT = Path(xfactor.__file__).parent
EXAMPLE = ROOT / "examples/plug-in"
REVISED = "Certify the minimum S-to-T route cost on this graph with edge B→T closed.\r\n"


class ScopeAmendment(unittest.TestCase):
    def setUp(self):
        fixture = ROOT / "tests/.runs"
        fixture.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=fixture)
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.parent = self.base / "original"
        self.goal = self.base / "revised.txt"
        self.goal.write_bytes(REVISED.encode())
        self.config = self.base / "corrected.json"
        self.checker = self.base / "updated.py"
        self.checker.write_text(
            "import json,sys\nfrom pathlib import Path\n"
            "from itertools import pairwise\n"
            "p=json.load(sys.stdin); c=p['response'].get('certificate', {})\n"
            "assert p['objective']==Path('revised.txt').read_bytes().decode()\n"
            "weights={(u,v):w for u,v,w in json.loads(Path('network.json').read_text()) "
            "if (u,v)!=('B','T')}\n"
            "route=c.get('route', []); cost=c.get('cost'); labels=c.get('labels', {})\n"
            "ok=(route[:1]==['S'] and route[-1:]==['T'] and all(e in weights for e in pairwise(route)) "
            "and sum(weights[e] for e in pairwise(route))==cost and labels.get('T',-1)-labels.get('S',-1)==cost "
            "and all(labels[v]-labels[u]<=w for (u,v),w in weights.items()))\n"
            "print(json.dumps(dict(status='verified' if ok else 'unresolved', detail='Route and potential check.', "
            "verified_claim=f'Minimum with B→T closed is {cost}.' if ok else '')))"
        )
        (self.base / "network.json").write_bytes((EXAMPLE / "network.json").read_bytes())
        self.config.write_text(
            json.dumps(
                {
                    "verifier": [sys.executable, self.checker.name],
                    "verifier_scope": "objective",
                    "verifier_objective": REVISED,
                    "evidence_files": ["network.json", self.checker.name, self.goal.name],
                }
            )
        )

    def command(self, *args, data=None, ok=True):
        result = subprocess.run(
            [sys.executable, *map(str, args)],
            cwd=self.base,
            input=json.dumps(data) if data else None,
            text=True,
            capture_output=True,
            check=False,
            timeout=10,
        )
        if not ok:
            self.assertNotEqual(result.returncode, 0)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def engine(self, *args, **kwargs):
        return self.command(ROOT / "xfactor.py", *args, **kwargs)

    def front(self, *args, **kwargs):
        return self.command(ROOT / "research", *args, **kwargs)

    def start(self, *, finish=False):
        self.engine(
            "start",
            "--goal-file",
            EXAMPLE / "objective.txt",
            "--config",
            EXAMPLE / "config.json",
            "--steps",
            "4",
            "--run",
            self.parent,
            "--involvement",
            "updates",
            "--learning",
            "end",
            "--follow-up",
            "focused",
        )
        if finish:
            result = self.front("--resume", self.parent)
            self.assertEqual((result["completed"], result["status"]), (2, "verified"))
            self.assertIn("7", result["latest"]["verified_claim"])
        return self.engine("status", self.parent)

    def test_revised_question_verifies_eight_and_preserves_prior_check(self):
        self.start(finish=True)
        before = self.engine("status", self.parent, "--attempt", 2)
        receipt = self.front("--amend", self.parent, "--goal-file", self.goal, "--config", self.config)
        self.assertEqual(receipt["transferred_rounds"], 2)
        child = Path(receipt["run"])
        packet = self.front("--resume", child)
        self.assertEqual(packet["objective"], REVISED)
        self.assertEqual(packet["amended_from"]["after_attempt"], 2)
        parent_finding = packet["predecessor_finding"]
        self.assertEqual(parent_finding["original_objective"], (EXAMPLE / "objective.txt").read_text())
        self.assertEqual(parent_finding["historical_check"]["verified_claim"], before["effective_check"]["verified_claim"])
        self.assertNotIn("certificate", parent_finding)
        self.assertNotIn("verified_claim", packet)

        def submit(packet, cert):
            return self.engine(
                "submit",
                child,
                "-",
                "--next",
                data={
                    "request_id": packet["request_id"],
                    "strategy": "Test the route against the corrected graph",
                    "claim": "Find the objective minimum",
                    "certificate": cert,
                },
            )

        next_packet = submit(packet, before["certificate"])
        self.assertEqual(next_packet["previous"][-1]["check"]["status"], "unresolved")
        self.assertNotIn("predecessor_finding", next_packet)
        final = submit(
            next_packet, {"route": ["S", "A", "T"], "cost": 8, "labels": {"S": 0, "A": 2, "B": 3, "T": 8}}
        )
        self.assertEqual(
            (final["status"], final["latest"]["verified_claim"]),
            ("verified", "Minimum with B→T closed is 8."),
        )
        self.assertEqual(self.engine("status", self.parent, "--attempt", 2), before)
        # Independent complete enumeration of simple paths; positive weights make this sufficient.
        edges = json.loads((EXAMPLE / "network.json").read_text())

        def feasible(seen, cost):
            if seen[-1] == "T":
                yield cost
            for u, v, w in edges:
                if u == seen[-1] and v not in seen and (u, v) != ("B", "T"):
                    yield from feasible([*seen, v], cost + w)

        self.assertEqual(sorted(feasible(["S"], 0)), [8, 11])
        parent = self.engine("status", self.parent)
        self.assertEqual(parent["amendments"][0]["run"], str(child))
        self.assertEqual(parent["steps"] + final["steps"], 4)

    def test_pending_amendment_withdraws_predecessor_after_operator_correction(self):
        self.start(finish=True)
        receipt = self.front("--amend", self.parent, "--goal-file", self.goal, "--config", self.config)
        child = Path(receipt["run"])
        original = self.front("--resume", child)
        self.assertIn("predecessor_finding", original)
        self.engine("context", self.parent, "--attempt", "2", "Recheck the route calibration.")
        refresh = self.front("--resume", child)
        self.assertNotIn("predecessor_finding", refresh)
        self.assertEqual(original["request_id"], refresh["request_id"])

    def test_explicit_command_model_uses_updated_target_and_shared_budget(self):
        self.start(finish=True)
        adapter = self.base / "command.py"
        adapter.write_text(
            "import json,sys\nfrom pathlib import Path\n"
            "p=json.load(sys.stdin)\n"
            "assert p['objective']==Path('revised.txt').read_bytes().decode()\n"
            "assert 'amended_from' in p\n"
            "c={'route':['S','A','T'],'cost':8,'labels':{'S':0,'A':2,'B':3,'T':8}}\n"
            "print(json.dumps(dict(request_id=p['request_id'],strategy='Close the bridge and check',"
            "claim='The optimum is 8',certificate=c)))\n"
        )
        cfg = json.loads(self.config.read_text())
        cfg["model"] = [sys.executable, adapter.name]
        self.config.write_text(json.dumps(cfg))
        receipt = self.front(
            "--amend", self.parent, "--goal-file", self.goal, "--config", self.config, "--rounds", "1"
        )
        delivered = self.front("--resume", receipt["run"])
        self.assertEqual(delivered["latest"]["verified_claim"], "Minimum with B→T closed is 8.")
        self.assertEqual(delivered["completed"], 1)
        self.assertEqual(self.engine("status", self.parent)["steps"], 3)

    def test_unanswered_original_keeps_round_private_notes_and_authority(self):
        self.start()
        self.engine("context", self.parent, "Private calibration notes.")
        pending = self.engine("next", self.parent)
        receipt = self.front("--amend", self.parent, REVISED)
        child = Path(receipt["run"])
        packet = self.front("--resume", child)
        parent_request = self.engine("next", self.parent)
        self.assertEqual(
            (parent_request["request_id"], parent_request["remaining"]), (pending["request_id"], 1)
        )
        self.assertEqual(parent_request["user_context"], pending["user_context"])
        self.assertEqual(packet["amended_from"]["pending_request_id"], pending["request_id"])
        self.assertNotIn("Private calibration", json.dumps(packet))
        successor = json.loads((child / "state.json").read_text())
        self.assertEqual(
            (successor["involvement"], successor["follow_up"], successor["learning"]),
            ("updates", "focused", "end"),
        )
        self.assertEqual(successor["config"]["knowledge"], "isolated")
        self.assertFalse({"model", "verifier", "capabilities"} & successor["config"].keys())
        self.assertEqual(packet["remaining"], 3)
        self.assertIn(
            "0 rounds are transferable", self.front("--amend", self.parent, "A different question", ok=False)
        )
        extra = self.front("--amend", self.parent, "A different question", "--additional-rounds", "2")
        self.assertEqual(
            (extra["source_round_limit"], extra["transferred_rounds"], extra["additional_rounds"]), (1, 0, 2)
        )

    def test_unbound_or_mismatched_objective_checker_cannot_close(self):
        self.start()
        cfg = json.loads(self.config.read_text())
        self.config.write_text(json.dumps(dict(cfg, verifier_objective="Different conditions.")))
        self.assertIn(
            "exact amended text",
            self.front("--amend", self.parent, REVISED, "--config", self.config, ok=False),
        )
        self.assertEqual(self.engine("status", self.parent)["steps"], 4)
        receipt = self.front(
            "--amend", self.parent, REVISED, "--config", EXAMPLE / "config.json", "--rounds", "1"
        )
        child = Path(receipt["run"])
        self.assertEqual(json.loads((child / "state.json").read_text())["config"]["verifier_scope"], "claim")
        self.assertIn("exact amended text", self.engine("equip", child, "--config", self.config, ok=False))

    def test_extended_packet_and_cancelled_pending_rounds_follow_current_allocation(self):
        self.start()
        first = self.engine("next", self.parent)
        self.engine("extend", self.parent, 2)
        extended = self.engine("next", self.parent)
        self.assertEqual((extended["request_id"], extended["remaining"]), (first["request_id"], 6))
        self.assertIn("5 rounds are transferable", self.front("--amend", self.parent, REVISED, "--rounds", "6", ok=False))
        with xfactor.locked(self.parent / ".lock"):
            self.assertEqual(self.front("--cancel", self.parent)["status"], "cancellation_requested")
        receipt = self.front("--amend", self.parent, REVISED)
        self.assertEqual((receipt["source_status"], receipt["source_round_limit"], receipt["transferred_rounds"]),
                         ("cancelled", 0, 6))
        self.assertEqual(self.engine("next", self.parent)["status"], "cancelled")
        self.assertEqual(self.front("--amend", self.parent, REVISED), receipt)

    def test_interrupted_and_concurrent_retries_charge_once(self):
        self.start(finish=True)
        original = amendment.os.replace

        def interrupted(src, dst):
            if Path(src).name == ".amendment-initial.json":
                raise OSError("test interruption")
            original(src, dst)

        with (
            patch.object(amendment.os, "replace", side_effect=interrupted),
            self.assertRaisesRegex(OSError, "interruption"),
        ):
            amendment.allocate(self.parent, REVISED, rounds=1)
        source = self.engine("status", self.parent)
        child = Path(source["amendments"][0]["run"])
        self.assertEqual(source["steps"], 3)
        self.assertFalse((child / "state.json").exists())
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as workers:
            receipts = list(
                workers.map(lambda _: self.front("--amend", self.parent, REVISED, "--rounds", "1"), range(3))
            )
        self.assertEqual(receipts, [receipts[0]] * 3)
        self.assertEqual(self.engine("status", self.parent)["steps"], 3)
        self.assertEqual(self.engine("status", child)["steps"], 1)
        self.assertIn(
            "already has", self.front("--amend", self.parent, REVISED, "--additional-rounds", "1", ok=False)
        )
