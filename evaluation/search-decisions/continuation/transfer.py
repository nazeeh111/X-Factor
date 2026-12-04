"""Check that a fresh model packet can recover a construction and its local exclusion."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from prepare import prepare_history, ROOT


def run(engine):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        science, prior = prepare_history(folder, engine)
        receiver = prior.with_name("follow-up")

        def cli(*args):
            return json.loads(subprocess.check_output([sys.executable, "-B", str(engine), *args],
                                                     cwd=science, text=True))

        cli("start", "--goal-file", "objective.txt", "--config", "config.json", "--run", receiver, "--steps", "2")
        packet = cli("next", receiver)
        leads = packet["related"]
        first = {"claims": [lead["prior_claim"] for lead in leads],
                 "attempts": [lead["attempt"] for lead in leads],
                 "intake": packet["research_check"]["required"]}
        config = json.loads((science / "archive-config.json").read_bytes())
        config["memory"] = False
        (science / "private.json").write_text(json.dumps(config))
        cli("equip", prior, "--config", "private.json")
        again = cli("next", receiver)
        return dict(first=first, after_opt_out=len(again["related"]),
                    same_pending_request=again["request_id"] == packet["request_id"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", type=Path, default=ROOT.parents[2] / "xfactor.py")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = run(args.engine.resolve())
    print(json.dumps(result, indent=2))
    claims = result["first"]["claims"]
    if args.check and (len(claims) != 2 or result["first"]["attempts"] != [1, 1]
                       or result["first"]["intake"] != "intake"
                       or sum("2501739991269376" in claim for claim in claims) != 1
                       or sum("54,910,659" in claim for claim in claims) != 1
                       or result["after_opt_out"] or not result["same_pending_request"]):
        raise SystemExit("Paired findings or opt-out behavior differed.")
