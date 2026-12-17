"""Compatibility boundary between archived profiles, pending ledgers and the research-only runtime."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from integrations import setup

ROOT = Path(__file__).resolve().parents[1]


class Upgrade(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name).resolve()
        self.profile = self.project / setup.PREFERENCES
        self.profile.parent.mkdir()
        self.run = self.project / "research-runs" / "case"
        self.path = self.run / "state.json"

    def invoke(self, file, *args, error=False):
        result = subprocess.run([sys.executable,"-B","-S",ROOT/file,*args], cwd=self.project, text=True,
                                input="", capture_output=True, timeout=120)
        self.assertEqual(result.returncode != 0, error, result.stderr)
        return result

    def test_obsolete_interfaces_rejected_before_writes(self):
        for file, args in (("research", ["--study", self.run]), ("research", ["--learning","off","goal"]),
                           ("research", ["--setup","--study-open","auto"]),
                           ("research", ["--setup","--learning","end"]),
                           ("xfactor.py", ["start","--learning","off","--run",self.run,"goal"]),
                           *(("integrations/passes.py", [x, self.run]) for x in ("learn","lesson","practice"))):
            with self.subTest(file=file,args=args):
                error = self.invoke(file, *args, error=True)
                self.assertNotIn("Traceback", error.stderr)
                self.assertFalse(self.path.exists())
                self.assertFalse(self.profile.exists())
        for pattern in ("study*", "practice.py", "learning.py"):
            self.assertFalse(list((ROOT / "integrations").glob(pattern)))

    def test_upgrade_versions_do_not_reprompt_or_expand_scope(self):
        for version in (1,2):
            settings = dict(version=version, learning="both", involvement="consult")
            expected = dict(involvement="consult")
            if version == 2:
                settings.update(study_open="auto", max_rounds=9, effort="custom", knowledge="isolated")
                expected.update(max_rounds=9, effort="custom", knowledge="isolated")
            self.profile.write_text(json.dumps(settings))
            raw = self.profile.read_bytes()
            with patch.object(setup,"ask",side_effect=AssertionError("repeated onboarding")):
                self.assertEqual(setup.run_preferences(self.project, interactive=True), expected)
            self.assertEqual(raw, self.profile.read_bytes())
            settings = self.invoke("research","--setup","--involvement","updates")
            self.assertNotIn("learning", settings.stdout)
            self.assertNotIn("study", settings.stdout.casefold())
            self.assertEqual(json.loads(self.profile.read_text()), dict(expected,version=3,involvement="updates"))

    def test_restore_exact_pending_id_and_private_legacy_data(self):
        packet = json.loads(self.invoke("research","--native","--knowledge","isolated","--run",self.run,
                                       "Check a measurement.").stdout)
        state=json.loads(self.path.read_text())
        state["learning"]="both"
        state["pending"]["learning"]={"field":"learning_note","instructions":"legacy private marker"}
        self.path.write_text(json.dumps(state))
        private=self.run / ".learner-practice" / "response.json"
        private.parent.mkdir()
        private.write_bytes(b'{"data":"private old answer"}')
        old_state=self.path.read_bytes()
        self.assertEqual(json.loads(self.invoke("research","--resume",self.path).stdout),packet)
        self.assertEqual(self.path.read_bytes(),old_state)
        self.assertEqual(private.read_bytes(),b'{"data":"private old answer"}')
        self.assertNotIn("learning",packet)

    def test_real_legacy_summary_shape_preserves_id_until_the_underlying_finding_changes(self):
        import xfactor
        old = {"strategy": "test the dual", "finding": "No independent verifier configured"}
        history = [dict(response=dict(strategy=old["strategy"], claim="Open", request_id=f"run-{i}"),
                        check=dict(status="unresolved",detail=old["finding"])) for i in range(5)]
        state = dict(history=history, config={"request_brief":True}, status="active",
                     objective="Explore the question", steps=6, id="run", pending=None)
        self.run.mkdir(parents=True)
        xfactor.prompt(self.run, state)
        state["pending"]["earlier"] = [old]
        state["pending"].pop("recorded_attempts")
        state["pending"].pop("capabilities")
        self.path.write_text(json.dumps(state))
        before=self.path.read_bytes()
        packet=json.loads(self.invoke("research","--resume",self.run).stdout)
        self.assertEqual(packet["request_id"], state["pending"]["request_id"])
        self.assertEqual(self.path.read_bytes(), before)
        history[0]["check"]["detail"]="A material change."
        self.path.write_text(json.dumps(state))
        changed=json.loads(self.invoke("research","--resume",self.run).stdout)
        self.assertNotEqual(changed["request_id"],packet["request_id"])
        self.assertEqual(changed["remaining"],1)

    def test_fresh_record_and_recheck_only_store_scientific_fields(self):
        (self.project / "checker.py").write_text("""import json,sys
packet=json.load(sys.stdin)
assert "learning_note" not in packet["response"]
assert packet["response"]["certificate"]["learning"]=="measured learning curve"
print(json.dumps(dict(status="partial",detail="Measured slope",verified_claim="The slope is 7.",
                      worked_example="PRIVATE worked",study_exercise="PRIVATE task",
                      teaching="PRIVATE prompt",learning_note="PRIVATE note")))
""")
        (self.project / "settings.json").write_text(json.dumps(dict(
            verifier=[sys.executable, "-BS", "checker.py"], evidence_files=["checker.py"])))
        reply = dict(strategy="fit", claim="slope", certificate={"learning": "measured learning curve"},
                     learning_note="PRIVATE response")
        (self.project / "reply.json").write_text(json.dumps(reply))
        recorded = self.invoke("research", "--record", "reply.json", "--config", "settings.json",
                               "--run", self.run, "Estimate the slope.")
        self.assertNotIn("PRIVATE", recorded.stdout)
        self.assertNotIn("PRIVATE", self.path.read_text())
        state = json.loads(self.path.read_bytes())
        original = state["history"][0]
        self.assertEqual(original["check"]["verified_claim"], "The slope is 7.")
        self.assertEqual(original["response"]["certificate"], reply["certificate"])
        # Keep archived annotations intact when an older certificate is tested again.
        original["check"]["worked_example"] = "PRIVATE historical"
        original["response"]["learning_note"] = "PRIVATE historical"
        self.path.write_text(json.dumps(state))
        checked = self.invoke("xfactor.py", "recheck", self.run)
        self.assertNotIn("PRIVATE", checked.stdout)
        reloaded = json.loads(self.path.read_bytes())
        self.assertEqual(reloaded["history"], state["history"])
        self.assertNotIn("PRIVATE", json.dumps(reloaded["rechecks"]))
        self.assertIn("The slope is 7.", self.invoke("research", "--trace", self.run).stdout)

    def test_clean_registered_first_responses(self):
        for host in setup.HOST_SKILLS:
            profile=json.loads(self.invoke("research","--setup","--host",host).stdout)
            self.assertNotIn("study",json.dumps(profile).lower())
            self.assertEqual((self.project/profile["skill"]).resolve(), (ROOT / setup.SKILL).resolve())
            packet = json.loads(self.invoke("research", "--native", "--run", self.run.parent / host, "Verify an estimate").stdout)
            self.assertEqual(packet["objective"],"Verify an estimate")
            self.assertNotIn("learning",packet)
            self.assertEqual(packet["remaining"],4)
