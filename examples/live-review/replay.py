"""Replay the recorded native submissions through a fresh Project Z session."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


EXAMPLE = Path(__file__).resolve().parent
PROJECT = EXAMPLE.parents[1]


def cli(*args, response=None):
    result = subprocess.run(
        args, cwd=PROJECT, input=response, text=True, capture_output=True, check=True
    )
    # The project entry point prints a run path before its JSON packet.
    output = result.stdout
    return json.loads(output[output.index("{"):])


def check(label, actual, expected):
    if actual != expected:
        raise SystemExit(f"{label}: expected {expected!r}, got {actual!r}")


def main():
    recorded = json.loads((EXAMPLE / "record.json").read_text())
    objective, steps = recorded["objective"], recorded["steps"]
    engine = (sys.executable, "xfactor.py")
    with TemporaryDirectory(prefix="xfactor-live-review-") as temporary:
        run = str(Path(temporary) / "run")
        packet = cli("./research", "--native", "--run", run, "--steps", str(steps), objective)
        for index, round_ in enumerate(recorded["rounds"], 1):
            check("packet objective", packet["objective"], objective)
            check("remaining", packet["remaining"], steps - index + 1)
            check("mode", packet["pathway"]["mode"], round_["mode"])
            check("required", packet["research_check"]["required"], round_["required"])
            if round_["required"] == "novelty":
                check(
                    "requested novelty candidate", packet["research_check"]["novelty_candidate"],
                    round_["response"]["research_check"]["candidate"],
                )
            response = dict(round_["response"], request_id=packet["request_id"])
            result = cli(*engine, "submit", run, "-", response=json.dumps(response))
            check("checker result", result, round_["check"])
            print(f'Round {index}: {round_["mode"]}, required={round_["required"]}, {result["status"]}')
            if index < steps:
                packet = cli(*engine, "next", run)
        expected = recorded["final"]
        status = cli(*engine, "status", run)
        check("final status", status["status"], expected["status"])
        check("completed rounds", status["completed"], expected["completed"])
        report = subprocess.run(
            (*engine, "report", run), cwd=PROJECT, text=True, capture_output=True, check=True
        ).stdout
        check("final report mode", f'Current pathway: {expected["mode"]}' in report, True)
        check("recorded novelty assessment", "Model-reported novelty research assessment" in report, True)
        print(f'Final: {expected["status"]}, {expected["mode"]}, {expected["completed"]} rounds')


if __name__ == "__main__":
    main()
