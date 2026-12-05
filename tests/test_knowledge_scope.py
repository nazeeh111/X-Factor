import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import xfactor

ENGINE = Path(__file__).resolve().parents[1] / "xfactor.py"


class KnowledgeScope(unittest.TestCase):
    def setUp(self):
        fixtures = ENGINE.parent / "tests" / ".runs"
        fixtures.mkdir(exist_ok=True)
        folder = tempfile.TemporaryDirectory(dir=fixtures)
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.local = self.base / "local"
        self.allowed = self.base / "allowed"
        self.denied = self.base / "denied"
        for project in (self.local, self.allowed, self.denied):
            (project / "research-runs").mkdir(parents=True)

    def cli(self, *args, ok=True):
        proc = subprocess.run([sys.executable, ENGINE, *map(str, args)], cwd=self.base,
                              capture_output=True, text=True, timeout=15)
        if not ok:
            self.assertNotEqual(proc.returncode, 0)
            return proc.stderr
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def prior(self, project, name, finding, mode=None, **settings):
        run = project / "research-runs" / name
        run.mkdir()
        if mode:
            settings.update(knowledge=mode, knowledge_root=str(project))
        state = {"config": settings, "cwd": str(project), "objective": "Study lattice parity.",
                 "status": "active", "history": [{"response": {"strategy": "Unchecked proposal",
                 "claim": "UNVERIFIED", "sources": [], "request_id": name, "certificate": [42]},
                 "check": {"status": "partial", "verified_claim": finding, "detail": finding}}]}
        path = run / "state.json"
        path.write_text(json.dumps(state))
        return path

    def start(self, mode, *sources, custom=None, extra=()):
        run = custom or self.local / "research-runs" / mode
        argv = ["start", "Explain lattice parity.", "--run", run, "--knowledge", mode,
                "--knowledge-root", self.local, *extra]
        for project in sources:
            argv += ["--knowledge-project", project]
        self.cli(*argv)
        return run

    def test_authorized_sources_source_privacy_duplicates_and_pending_refresh(self):
        visible = self.prior(self.allowed, "old", "A lattice parity obstruction.")
        self.prior(self.allowed, "duplicate", "A lattice parity obstruction.", "authorized")
        protected = self.prior(self.allowed, "protected", "Private project lemma.", "project")
        self.prior(self.allowed, "private", "Isolated lemma.", "isolated")
        self.prior(self.allowed, "opt-out", "Forbidden legacy lemma.", memory=False)
        self.prior(self.denied, "forbidden", "Denied project lemma.")
        self.prior(self.local, "ours", "Our independent lemma.", "project")
        for name, target in (("linked-run", self.denied / "research-runs" / "forbidden"),
                             ("linked-state", self.denied / "research-runs" / "forbidden" / "state.json")):
            link = self.allowed / "research-runs" / name
            if name == "linked-state":
                link.mkdir()
                link /= "state.json"
            link.symlink_to(target)
        run = self.start("authorized", self.allowed, self.allowed / "research-runs", self.allowed)
        first = self.cli("next", run)
        self.assertEqual({lead["prior_claim"] for lead in first["related"]},
                         {"A lattice parity obstruction.", "Our independent lemma."})
        self.assertEqual(len(first["related"]), 2)
        for lead in first["related"]:
            self.assertTrue(Path(lead["record"]).is_file())
            self.assertEqual(lead["evidence"]["status"], "unresolved")
        self.assertEqual(json.loads((run / "state.json").read_text())["pending"]["related"], [])
        for file in (visible, visible.parent.parent / "duplicate" / "state.json"):
            peer = json.loads(file.read_text())
            peer["configuration_history"] = [{"config": {"memory": False}, "attempts": 1}]
            file.write_text(json.dumps(peer))
        latest = self.cli("next", run)
        self.assertEqual(latest["request_id"], first["request_id"])
        self.assertEqual([row["prior_claim"] for row in latest["related"]], ["Our independent lemma."])
        # Moving the selected directory and substituting a symlink never changes the grant.
        self.allowed.rename(self.base / "moved")
        self.allowed.symlink_to(self.denied)
        self.assertEqual(self.cli("next", run)["related"], latest["related"])
        self.assertFalse(protected.exists())

    def test_authorized_peer_cannot_delegate_file_access_or_leak_model_sources(self):
        path = self.prior(self.allowed, "transfer", "The lattice parity bound is sharp.", "authorized")
        peer = json.loads(path.read_text())
        peer["config"].update(evidence_root=str(self.denied), evidence_files=["secret"])
        peer["history"][0]["response"]["sources"] = ["PRIVATE SOURCE"]
        peer["history"].append({"response": {"certificate": [1], "request_id": "unresolved"},
                                "check": {"status": "unresolved", "detail": "Lattice parity obstructions.",
                                          "evidence_sha256": {"secret": "a" * 64}}})
        path.write_text(json.dumps(peer))
        run = self.start("authorized", self.allowed)
        state = json.loads((run / "state.json").read_text())
        with mock.patch.object(xfactor, "evidence_snapshot", side_effect=AssertionError("peer followed external paths")), \
             mock.patch.object(xfactor, "recent_claim_checks", side_effect=AssertionError("peer scanned receipts")):
            lead, = xfactor.context(run, state)
        self.assertEqual((lead["record"], lead["request_id"], lead["sources"]), (str(path), "transfer", []))
        self.assertEqual(lead["prior_claim"], "The lattice parity bound is sharp.")

    def test_custom_run_and_checker_equipment_keep_launch_scope(self):
        self.prior(self.local, "local", "Local bound.", "project")
        self.prior(self.allowed, "foreign", "Foreign bound.", "authorized")
        self.prior(self.denied, "foreign", "Denied bound.", "authorized")
        run = self.start("project", custom=self.denied / "research-runs" / "reader")
        self.assertEqual([x["prior_claim"] for x in self.cli("next", run)["related"]], ["Local bound."])
        config = self.base / "checker.json"
        config.write_text(json.dumps({"knowledge": "authorized", "knowledge_projects": [str(self.denied)]}))
        self.cli("equip", run, "--config", config)
        self.assertEqual([x["prior_claim"] for x in self.cli("next", run)["related"]], ["Local bound."])
        same = self.start("authorized", self.allowed / "research-runs")
        self.cli("equip", same, "--config", config)
        self.assertEqual([x["prior_claim"] for x in self.cli("next", same)["related"]], ["Local bound."])
        config.write_text('{"knowledge":"project"}')
        self.cli("equip", same, "--config", config)
        self.assertEqual([x["prior_claim"] for x in self.cli("next", same)["related"]], ["Local bound."])
        config.write_text('{"knowledge":"isolated"}')
        self.cli("equip", same, "--config", config)
        config.write_text('{"memory":true}')
        self.cli("equip", same, "--config", config)
        self.assertEqual(self.cli("next", same)["related"], [])
        isolated = self.start("isolated")
        self.cli("equip", isolated, "--config", config)
        self.assertEqual(self.cli("next", isolated)["related"], [])

    def test_equipment_intersects_grants_and_conditional_facts_keep_their_premises(self):
        for project, condition in ((self.allowed, "Positive offsets."), (self.denied, "Negative offsets.")):
            path = self.prior(project, "lemma", "The lattice bound is three.", "authorized")
            peer = json.loads(path.read_text())
            peer["history"][0]["check"].update(status="conditional", assumptions=[condition])
            path.write_text(json.dumps(peer))
        legacy_reader = self.allowed / "research-runs" / "local_reader"
        self.cli("start", "Lattice parity", "--run", legacy_reader)
        local, = self.cli("next", legacy_reader)["related"]
        self.assertEqual((local["prior_claim"], local["evidence"]["assumptions"]),
                         ("The lattice bound is three.", ["Positive offsets."]))
        run = self.start("authorized", self.allowed, self.denied)
        leads = self.cli("next", run)["related"]
        self.assertEqual({tuple(row["evidence"]["assumptions"]) for row in leads},
                         {("Positive offsets.",), ("Negative offsets.",)})
        config = self.base / "config.json"
        config.write_text(json.dumps({"knowledge_projects": [self.allowed.name]}))
        self.cli("equip", run, "--config", config)
        path = run / "state.json"
        state = json.loads(path.read_text())
        self.assertEqual(state["config"]["knowledge_projects"], [str(self.allowed)])
        packet = self.cli("next", run)
        self.assertEqual([row["evidence"]["assumptions"] for row in packet["related"]], [["Positive offsets."]])
        # A saved broad configuration from an older engine cannot revive a revoked store on resume.
        state = json.loads(path.read_text())
        state["configuration_history"].append({"config": state["config"].copy(), "attempts": 0})
        state["config"]["knowledge_projects"] = [str(self.allowed), str(self.denied)]
        path.write_text(json.dumps(state))
        self.assertEqual(self.cli("next", run)["related"], packet["related"])
        config.write_text(json.dumps({"knowledge": "authorized", "knowledge_projects": [str(self.denied)]}))
        self.cli("equip", run, "--config", config)
        self.assertEqual(self.cli("next", run)["related"], [])

    def test_configuration_caps_profile_and_explicit_request(self):
        config = self.base / "trusted.json"
        self.prior(self.allowed, "one", "Authorized bound.", "authorized")
        self.prior(self.denied, "two", "Forbidden bound.", "authorized")
        config.write_text(json.dumps({"knowledge": "authorized", "knowledge_projects": [str(self.allowed)]}))
        options = ["start", "Lattice", "--run", self.local / "bad", "--knowledge", "authorized",
                   "--knowledge-root", self.local, "--config", config]
        self.assertIn("allowlist", self.cli(*options, "--knowledge-project", self.denied, ok=False))
        for index, restriction in enumerate(({"memory": False}, {"knowledge": "isolated"}, {"knowledge": "project"})):
            config.write_text(json.dumps(restriction))
            run = self.start("authorized", self.allowed, extra=["--config", config], custom=self.local / str(index))
            self.assertEqual(self.cli("next", run)["related"], [])
            scope = json.loads((run / "state.json").read_text())["config"]["knowledge"]
            self.assertEqual(scope, "project" if restriction.get("knowledge") == "project" else "isolated")

    def test_rejects_unbounded_or_unspecified_authorization(self):
        options = ["start", "lattice", "--knowledge", "authorized", "--knowledge-root", self.local,
                   "--run", self.local / "bad"]
        self.assertIn("at least one", self.cli(*options, ok=False))
        link = self.base / "linked"
        link.symlink_to(self.denied)
        for unsafe in (Path.home(), Path("/"), self.base / "missing", link, link / "research-runs"):
            self.cli(*options, "--knowledge-project", unsafe, ok=False)
