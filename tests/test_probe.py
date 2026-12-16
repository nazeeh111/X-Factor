import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from integrations import probe
import xfactor


ROOT = Path(xfactor.__file__).parent
SETTINGS = [8, 12, 14, 16, 20]
GOAL = "Certify the smallest absolute triangular calibration error among the five registered settings.\n"

CHECKER = '''import json, sys
from pathlib import Path
with Path("calls").open("a") as out:
    out.write("check\\n")
packet = json.load(sys.stdin)
assert packet["objective"] == Path("goal.txt").read_bytes().decode("utf-8")
c = packet["response"]["certificate"]
xs = json.loads(Path("domain.json").read_text())
def error(x):
    target = int(sys.argv[1]) if len(sys.argv) > 1 else 101
    return abs(x * (x + 1) // 2 - target)
x = c.get("x")
if c.get("change_evidence"):
    Path("domain.json").write_text(json.dumps(xs + [15]))
if x not in xs:
    result = dict(status="unresolved", feasible=False, detail="Outside the registered domain.",
                  domain_size=len(xs))
elif c.get("qualitative"):
    result = dict(status="partial", detail="Setting exists.")
else:
    proved = c.get("lower_bound") == error(x) == min(map(error, xs))
    result = dict(status="verified" if proved else "partial", detail="Feasible setting.",
                  progress_metric=dict(name="error", scope="registered domain", direction="min", value=error(x)))
print(json.dumps(result))
'''

# This project-specific reference uses the same checker budget, goal and search policy.
PROJECT_TOOL = '''import json, subprocess, sys
p = json.load(sys.stdin)
observed = []
for c in p["input"]["candidates"]:
    req = dict(objective=p["objective"], response=dict(certificate=c["certificate"]))
    check = json.loads(subprocess.check_output([sys.executable, "check.py"], input=json.dumps(req).encode()))
    observed.append((check["progress_metric"]["value"], c["id"]))
value, name = min(observed)
print(json.dumps(dict(best_id=name, best_value=value)))
'''

# A deterministic, text-only command. Its scientific feedback comes solely from each prompt.
COMMAND = '''import json, sys
with open("model-calls", "a") as counter:
    counter.write("turn\\n")
p = json.loads(sys.stdin.read().split("\\n\\n", 1)[1])
mode = sys.argv[1]
xs = [8, 12, 14, 16, 20]
attempt = 6 - p["remaining"]
if mode == "serial" and attempt < len(xs):
    response = dict(certificate=dict(x=xs[attempt]))
elif mode != "serial" and attempt == 0:
    candidates = [dict(id=str(x), certificate=dict(x=x)) for x in xs]
    response = dict(tool_call=dict(name="try_settings", input=dict(candidates=candidates)))
else:
    if mode == "serial":
        winner = p["checked_progress"]["best"]
        x, value = xs[winner["attempt"]-1], winner["value"]
    else:
        observation = p["previous"][-1]["check"]["observation"]
        winner = observation["groups"][0] if mode == "portable" else observation
        x, value = int(winner["best_id"]), winner["best_value"]
    response = dict(certificate=dict(x=x, lower_bound=value))
response.update(strategy="Compare the fixed settings.", claim="Calibration error.", sources=[], next_action="Check the minimum.")
print(json.dumps(response))
'''


class ProbeTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.work = Path(work.name)
        self.goal = self.work / "goal.txt"
        self.config = self.work / "checker.json"
        self.input = self.work / "domain.json"
        self.goal.write_bytes(GOAL.encode())
        self.input.write_text(json.dumps(SETTINGS))
        (self.work / "check.py").write_text(CHECKER)
        self.cfg = {"verifier": [sys.executable, "check.py"], "evidence_files": ["check.py", "domain.json"],
                    "memory": False, "timeout": 20}
        self.config.write_text(json.dumps(self.cfg))

    def packet(self, *certificates):
        items = [{"id": str(n), "certificate": cert} for n, cert in enumerate(certificates)]
        return {"objective": GOAL, "input": {"candidates": items}}

    def cli(self, packet, *, standalone=True):
        return subprocess.run([sys.executable, str(ROOT / "integrations/probe.py"),
                               "--config", str(self.config), "--goal-file", str(self.goal),
                               *(["--standalone"] if standalone else [])],
                              input=packet, cwd=self.work, capture_output=True)

    def count(self, name="calls"):
        path = self.work / name
        return len(path.read_text().splitlines()) if path.exists() else 0

    def test_measured_infeasible_and_unmeasured(self):
        packet = self.packet({"x": 8, "progress_metric": -999}, {"x": 14}, {"x": 0}, {"x": 16, "qualitative": True})
        run = self.cli(json.dumps(packet).encode())
        self.assertEqual(run.returncode, 0, run.stdout)
        result = json.loads(run.stdout)
        self.assertEqual(result["groups"][0]["best_id"], "1")
        self.assertEqual(result["groups"][0]["best_value"], 4)
        self.assertEqual([r["measurement"] for r in result["results"]], ["measured", "measured", "infeasible", "unmeasured"])
        self.assertEqual([r.get("value") for r in result["results"]], [65, 4, None, None])
        self.assertEqual(result["results"][2]["feedback"], {"domain_size": 5})
        self.assertEqual(result["evidence_sha256"], xfactor.evidence_snapshot(self.work, self.cfg["evidence_files"]))

    def test_rejects_bad_envelopes_before_calling_checker(self):
        valid = self.packet({"x": 8})
        unbound = self.cli(json.dumps(valid).encode(), standalone=False)
        self.assertNotEqual(unbound.returncode, 0)
        self.assertIn("bind_verifier", json.loads(unbound.stdout)["research_failure"])
        bad_items = [[], [{"id": "bad\n", "certificate": 0}], [{"id": "x", "certificate": None}],
                     [{"id": "x", "certificate": 0, "verifier": ["other"]}],
                     [valid["input"]["candidates"][0]] * 2, [{"id": str(i), "certificate": 0} for i in range(17)]]
        packets = [dict(valid, objective=GOAL.rstrip()), dict(valid, verifier=["other"]),
                   dict(valid, input=dict(valid["input"], config="other")),
                   *(dict(valid, input={"candidates": values}) for values in bad_items)]
        for packet in packets:
            with self.subTest(packet=packet), self.assertRaises(ValueError):
                probe.probe(self.config, self.goal, packet)
        overflow = json.dumps(valid).replace('{"x": 8}', '1e500')
        for data in (b'{"objective":"","objective":"","input":{}}', b"x" * (xfactor.LIMIT + 1), overflow.encode()):
            self.assertNotEqual(self.cli(data).returncode, 0)
        self.config.write_text(json.dumps(dict(self.cfg, evidence_files=[])))
        with self.assertRaisesRegex(ValueError, "register"):
            probe.probe(self.config, self.goal, valid)
        self.assertEqual(self.count(), 0)

    def test_drift_during_and_between_checks_discards_batch(self):
        run = self.cli(json.dumps(self.packet({"x": 14}, {"x": 8, "change_evidence": True})).encode())
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(set(json.loads(run.stdout)), {"research_failure"})
        self.assertIn("changed", json.loads(run.stdout)["research_failure"])
        old = xfactor.verify
        def between(state, response):
            result = old(state, response)
            if response["request_id"] == "probe-0":
                self.input.write_text(json.dumps([*SETTINGS, 10]))
            return result
        with mock.patch.object(xfactor, "verify", side_effect=between), self.assertRaisesRegex(ValueError, "changed"):
            probe.probe(self.config, self.goal, self.packet({"x": 14}, {"x": 8}), standalone=True)

    def test_exact_ties_scope_direction_conditional_and_assumptions(self):
        metric = dict(name="error", scope="domain", direction="min", value=1)
        denominator = 10**24
        lower = {"numerator": denominator - 1, "denominator": denominator}
        equivalent = {"numerator": 2*denominator - 2, "denominator": 2*denominator}
        def check(overrides=None, **changes):
            return dict({"detail": "feasible", "status": "partial", "progress_metric": dict(metric, **(overrides or {}))}, **changes)
        checks = [check(), check({"value": lower}), check({"value": equivalent}), check({"scope": "finite subset"}),
                  check({"direction": "max"}), check({"direction": "max", "value": 2}), check(status="conditional"),
                  check(status="conditional", assumptions=["A"]), check(status="conditional", assumptions=["B"])]
        items = [{"id": str(i)} for i in range(len(checks))]
        result = probe.summarize(items, checks)
        self.assertEqual([g["best_id"] for g in result["groups"]], ["1", "3", "5", "6", "7", "8"])
        self.assertEqual(result["groups"][0]["best_value"], lower)
        with self.assertRaisesRegex(ValueError, "infeasible"):
            probe.summarize(items[:1], [check(feasible=False)])

    def test_qualifications_and_integer_domain_survive_candidate_probe(self):
        def row(value, detail="grid", **fields):
            return dict(status="conditional", assumptions={"grid": 1}, detail=detail,
                        progress_metric=dict(name="count", direction="min", scope="all", value=value, **fields))
        fraction = {"numerator": 401, "denominator": 2}
        checks = [row(fraction, integer_bound="upper"), row(200, integer_bound="upper"),
                  row(200), row(199, "subgrid")]
        result = probe.summarize([dict(id=str(i)) for i in range(len(checks))], checks)
        self.assertEqual([g["best_id"] for g in result["groups"]], ["0", "2", "3"])
        self.assertEqual(result["groups"][0]["best_value"], fraction)
        self.assertEqual(result["groups"][0]["effective_value"], 200)

    def test_only_registered_inputs_and_opted_in_tools_get_a_freshness_check(self):
        state = dict(id="binding", cwd=str(self.work), objective=GOAL, config=self.cfg)
        binding = xfactor.verifier_identity_sha256(state)
        for changes in ({"verifier": [sys.executable, "other.py"]}, {"verifier_scope": "claim"},
                        {"evidence_files": ["check.py"]}, {"evidence_root": "other"}):
            self.assertNotEqual(binding, xfactor.verifier_identity_sha256(dict(state, config=dict(self.cfg, **changes))))
        self.assertNotEqual(binding, xfactor.verifier_identity_sha256(dict(state, cwd=str(self.work.parent))))
        spoof = {"verifier_sha256": binding, "evidence_sha256": {"unregistered.dat": "example"}}
        spec = {"argv": ["any-command"]}
        with mock.patch.object(xfactor, "invoke", return_value=spoof), mock.patch.object(xfactor, "evidence_snapshot") as read:
            ordinary = xfactor.run_capability(self.work, state, "test-1", "custom", spec, {})
            self.assertEqual(ordinary["observation"], spoof)
            self.assertNotIn("bound_verifier_sha256", ordinary)
            bound = xfactor.run_capability(self.work, state, "test-2", "custom", dict(spec, bind_verifier=True), {})
            self.assertNotIn("observation", bound)
            self.assertTrue(bound["needs_recheck"])
            read.assert_not_called()

    def test_formal_submission_rechecks_winner_after_observation(self):
        tool = [sys.executable, str(ROOT / "integrations/probe.py"), "--config", str(self.config),
                "--goal-file", str(self.goal)]
        cfg = dict(self.cfg, capabilities={"probe": {"argv": tool, "description": "Explore candidate settings.",
                                                   "bind_verifier": True}})
        state = dict(id="drift", status="active", objective=GOAL, config=cfg, cwd=str(self.work),
                     history=[], pending=None, steps=2)
        def submit(**fields):
            packet = xfactor.prompt(self.work, state)
            return xfactor.submit(self.work, state, dict(request_id=packet["request_id"], strategy="check",
                                                        claim="calibration", sources=[], **fields))
        request = self.packet({"x": 8}, {"x": 14})
        observation = submit(tool_call={"name": "probe", "input": request["input"]})
        self.assertEqual(observation["observation"]["groups"][0]["best_id"], "1")
        self.assertEqual(observation["status"], "unresolved")
        self.input.write_text(json.dumps([8, 12, 16, 20]))
        actual = submit(certificate={"x": 14, "lower_bound": 4})
        self.assertEqual((actual["status"], actual["feasible"]), ("unresolved", False))
        self.assertIsNone(xfactor.checked_progress(state))

    def test_next_packet_withdraws_stale_probe_and_equipping_restores_comparison(self):
        wrapper = self.work / "relative-wrapper.sh"
        wrapper.write_text('exec "$1" -I "$2" --config checker.json --goal-file goal.txt\n')
        tool = {"argv": ["/bin/sh", wrapper.name, sys.executable, str(ROOT / "integrations/probe.py")],
                "description": "Check settings through a project launcher.", "bind_verifier": True}
        cfg = dict(self.cfg, capabilities={"try_settings": tool})
        self.config.write_text(json.dumps(cfg))
        run = self.work / "native-run"
        def command(op, *args, data=None):
            return json.loads(subprocess.check_output(
                [sys.executable, str(ROOT / "xfactor.py"), op, *map(str, args)], cwd=self.work,
                input=json.dumps(data).encode() if data else None))
        def submit(call):
            request = command("next", run)
            response = dict(request_id=request["request_id"], strategy="compare", claim="calibration", tool_call=call)
            return command("submit", run, "-", data=response)
        command("start", "--run", run, "--config", self.config, "--goal-file", self.goal, "--steps", "12")
        call = {"name": "try_settings", "input": self.packet({"x": 8}, {"x": 14})["input"]}
        original = submit(call)["observation"]
        self.assertEqual(original["groups"][0]["best_id"], "1")
        pending = command("next", run)
        self.input.write_text(json.dumps([8, 12, 16, 20]))
        refreshed = command("next", run)
        self.assertNotEqual(refreshed["request_id"], pending["request_id"])
        stale = refreshed["previous"][-1]["check"]
        self.assertTrue(stale["needs_recheck"])
        self.assertNotIn("observation", stale)
        self.assertEqual(stale["changed_inputs"], ["domain.json"])
        read = submit({"name": refreshed["recorded_observations"]["tool"], "input": {"attempt": 1, "page": 1}})
        self.assertEqual(read["observation"]["evidence_status"], "historical_probe")
        self.assertEqual(json.loads(read["observation"]["json_text"]), original)
        self.assertEqual(submit(call)["observation"]["groups"][0]["best_id"], "0")
        self.assertEqual(command("next", run)["previous"][-1]["check"]["observation"]["groups"][0]["best_value"], 65)
        # Changing only checker argv on disk leaves the active run bound to the previous target.
        cfg["verifier"] = [sys.executable, "check.py", "36"]
        self.config.write_text(json.dumps(cfg))
        count = self.count()
        mismatch = submit(call)
        self.assertNotIn("observation", mismatch)
        self.assertIn("differs from the run's equipped verifier", mismatch["detail"])
        self.assertEqual(self.count(), count)
        command("equip", run, "--config", self.config)
        current = command("next", run)
        self.assertNotIn("observation", current["previous"][-2]["check"])
        aligned = submit(call)["observation"]
        self.assertEqual(aligned["groups"][0]["best_value"], 0)
        self.assertNotEqual(aligned["verifier_sha256"], original["verifier_sha256"])

    def test_command_model_matches_project_batch_and_serial_checks(self):
        (self.work / "command.py").write_text(COMMAND)
        (self.work / "project.py").write_text(PROJECT_TOOL)
        # Independent enumeration uses the sum 1 + ... + x in place of the checker's product formula.
        strongest = min((abs(sum(range(1, x + 1)) - 101), x) for x in SETTINGS)
        self.assertEqual(strongest, (4, 14))
        for mode, turns in (("serial", 6), ("project", 2), ("portable", 2)):
            with self.subTest(mode=mode):
                cfg = self.cfg.copy()
                # A tool turn may launch five separately limited checker processes.
                cfg["timeout"] = 120
                if mode != "serial":
                    argv = [sys.executable, "project.py"] if mode == "project" else [
                        sys.executable, str(ROOT / "integrations/probe.py"), "--config", str(self.config), "--goal-file", str(self.goal)]
                    cfg["capabilities"] = {"try_settings": {"argv": argv, "description": "Probe the proposed candidates."}}
                    if mode == "portable":
                        cfg["capabilities"]["try_settings"]["bind_verifier"] = True
                config = self.work / (mode + ".json")
                config.write_text(json.dumps(cfg))
                run = self.work / mode
                before = self.count()
                model_before = self.count("model-calls")
                subprocess.run([sys.executable, str(ROOT / "research"), "--config", str(config), "--steps", "6",
                                "--goal-file", str(self.goal), "--involvement", "autonomous",
                                "--run", str(run), "--model", sys.executable, "command.py", mode], cwd=self.work,
                               capture_output=True, check=True)
                state = json.loads((run / "state.json").read_text())
                history = state["history"]
                self.assertEqual((self.count() - before, len(history), state["status"]), (6, turns, "verified"))
                self.assertEqual(self.count("model-calls") - model_before, turns)
                cert = history[-1]["response"]["certificate"]
                self.assertEqual((cert["lower_bound"], cert["x"]), strongest)
                self.assertEqual(history[-1]["check"]["progress_metric"]["value"], strongest[0])
                if mode != "serial":
                    self.assertEqual(history[0]["check"]["status"], "unresolved")
                    self.assertNotIn("progress_metric", history[0]["check"])


if __name__ == "__main__":
    unittest.main()
