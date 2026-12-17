"""Replay an absent calibration file alongside a real correction to another panel."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from compare import ENGINE, GOAL, execute, packets, solve


def require(condition, message):
    if not condition:
        raise ValueError(message)


def replay(root):
    cli = ENGINE/"research"
    proposals = packets(root)
    run = root/"r"
    q = execute(root, cli, "--native", GOAL, "--config", "config.json", "--run", run, "--steps", "6")
    for i in (1, 3, 9):  # Two counts and the storage implication of the first count.
        reply = dict(proposals[i], request_id=q["request_id"], strategy="Enumerate histogram counts.",
                     claim="Check the proposed value.")
        if i == 9:
            reply["depends_on"] = [1]
        q = execute(root, ENGINE/"xfactor.py", "submit", run, "-", "--next", data=reply)
    checkpoint = run/"state.json"
    history = json.loads(checkpoint.read_bytes())["history"]
    require([h["check"]["status"] for h in history] == ["partial","partial","conditional"], "Setup")
    first = root/"0.json"
    second = root/"1.json"
    saved = first.read_bytes()
    corrected = json.loads(second.read_bytes())
    corrected["moment1"] = 211
    require(solve(corrected)["count"] != proposals[3]["certificate"]["value"], "Ineffective correction")
    second.write_text(json.dumps(corrected))
    first.rename(root/"offline")
    down = execute(root, cli, "--retest", run)
    require(down["unavailable"] == [1] and down["rechecked"] == [2], "Missed the second panel")
    require([r["state"] for r in down["findings"]] == ["stale","unresolved","blocked"], "Unsafe reuse")
    first.write_bytes(saved+b"\n")  # Restored values under a different file digest.
    up = execute(root, cli, "--retest", run)
    require(up["rechecked"] == [1,3], "Wrong recovery set")
    require([r["state"] for r in up["findings"]] == ["current","unresolved","current"], "Wrong evidence")
    require(up["findings"][2]["status"] == "conditional", "Lost conditions")
    require(json.loads(checkpoint.read_bytes())["history"] == history, "Changed original evidence")
    require(down["remaining"] == up["remaining"] == 3, "Charged another research round")
    for event in (down, up):
        print(event["rechecked"], [row["state"] for row in event["findings"]])


if __name__ == "__main__":
    with TemporaryDirectory() as work:
        replay(Path(work).resolve())
