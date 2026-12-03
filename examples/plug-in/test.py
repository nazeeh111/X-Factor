"""Run the public entry point and submit adverse controls through the engine."""
import copy
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

EXAMPLE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("X_FACTOR_ROOT", EXAMPLE.parents[1])).resolve()


def run(program, *args, payload=None):
    command = [str(ROOT / program)]
    if program.endswith(".py"):
        command.insert(0, sys.executable)
    result = subprocess.run(
        [*command, *map(str, args)],
        input=json.dumps(payload) if payload is not None else None,
        text=True, capture_output=True, cwd=ROOT, check=True,
    )
    return json.loads(result.stdout)


def main():
    if not (ROOT / "research").is_file():
        sys.exit("Set X_FACTOR_ROOT to the X Factor checkout to test this copied plug-in.")
    with tempfile.TemporaryDirectory(prefix="xf-route-") as temp:
        directory = Path(temp)
        config = EXAMPLE / "config.json"
        goal = EXAMPLE / "objective.txt"
        replay = directory / "replay"
        summary = run("research", "--config", config, "--goal-file", goal, "--run", replay)
        assert (summary["status"], summary["completed"]) == ("verified", 2), summary
        state = json.loads((replay / "state.json").read_text())
        candidate = state["history"][-1]["response"]
        state_path = replay / "state.json"
        committed = state_path.read_bytes()
        changed = dict(candidate["certificate"], cost=candidate["certificate"]["cost"] + 1)
        trial_path = directory / "alternative.json"
        trial_path.write_text(json.dumps(changed))
        explanation = subprocess.check_output(
            [sys.executable, str(ROOT / "integrations/passes.py"), "lesson", str(replay),
             "--try-certificate", str(trial_path)], text=True)
        assert "Alternative certificate** — unresolved" in explanation
        assert state_path.read_bytes() == committed
        assert state["history"][0]["check"]["observation"] == candidate["certificate"]
        assert summary["latest"]["verified_claim"] == "The minimum total route cost from S to T is 7."

        native = directory / "native"
        native.mkdir()
        for name in ("network.json", "objective.txt", "check.py"):
            (native / name).write_bytes((EXAMPLE / name).read_bytes())
        settings = json.loads(config.read_text())
        del settings["model"]
        native_config = native / "config.json"
        native_config.write_text(json.dumps(settings))

        def submit(name, objective, response):
            path = directory / name
            run("xfactor.py", "start", "--config", native_config, "--goal-file", objective, "--run", path)
            packet = run("xfactor.py", "next", path)
            return run("xfactor.py", "submit", path, "-", payload={
                **response, "request_id": packet["request_id"],
            })

        expensive = copy.deepcopy(candidate)
        expensive["claim"] = "The exact minimum is 8."
        expensive["certificate"].update(cost=8, route=["S", "A", "T"])
        expensive["certificate"]["labels"]["T"] = 8
        result = submit("expensive", goal, expensive)
        assert result["status"] == "unresolved" and "edge bound for B → T" in result["detail"], result
        weaker = native / "weaker.txt"
        weaker.write_text("Find a route costing no more than 8 from S to T.\n")
        result = submit("weaker", weaker, candidate)
        assert result["status"] == "unresolved" and "exact objective" in result["detail"], result
        print("Verified cost 7 in two replay rounds. Rejected a feasible cost-8 route as optimal and rejected a changed objective.")


if __name__ == "__main__":
    main()
