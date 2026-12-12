"""Additional release checks prompted by an independent audit. The trial code stays frozen."""
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path

import bench
import training

HERE = Path(__file__).resolve().parent


def require(test, reason):
    if not test:
        raise ValueError(reason)


def digest(data):
    return sha256(data).hexdigest()


def inventory(row, pins):
    """Recreate method, runtime, configuration, public data and no-extra-file checks."""
    materials = row["materials"]
    plan = row["plan"]
    arm = plan["arm"]
    task = plan["task"]
    common = ["training.json", "panels.py", "priority.py", "training.py"]
    prompt = f"Task {task}. L = {training.TASKS[task]}.\n\n" + (HERE / "question.txt").read_text()
    ignore = ("*.pyc\n__pycache__/\nclock.json\nevents.jsonl\nDONE\nworker.lock\nSTART\n.delivery/\n"
              "autoresearch/\n.asks/\n.public/\nrun/\nentry.json\nCLOSED\n")
    instruction = bench.METHODS.get(arm, bench.METHODS["engine"])
    expected = {
        ".gitignore": digest(ignore.encode()),
        "METHOD.md": digest((bench.COMMON + "\n\n" + instruction + "\n").encode()),
        "policy.txt": digest(b"d\n"),
        "task.txt": digest(prompt.encode()),
        **{name: digest((HERE / name).read_bytes()) for name in common + ["ask.py"]},
    }
    if arm in {"revised", "frozen"}:
        version = "record" if arm == "revised" else arm
        engine = {k.removeprefix("engine/"): v for k, v in materials.items() if k.startswith("engine/")}
        require(bench.stage.digest_map(engine) == pins["engines"][version], "Runtime does not match assignment")
        expected.update({"engine/" + k: value for k, value in engine.items()})
        config = dict(verifier=["python3", "-B", "-S", "training.py", task],
                      memory=False, live_research=True, evidence_files=["task.txt", *common], timeout=180)
        expected["config.json"] = digest(json.dumps(config).encode())
    if arm == "auto":
        baseline = json.loads((bench.desks.ARCHIVE / "baseline.json").read_bytes())
        for f in baseline["files"]:
            name = f["path"].removeprefix(".agents/skills/autoresearch/")
            expected["method/" + name] = f["sha256"]
    require(materials == expected, "Unexpected participant materials")


def timeline(row):
    """Require complete, causal receipts. Check feedback preceding and following each proposal."""
    stop = row["stop"]
    limit = row["plan"]["seconds"]
    replies = row["feedback"]
    requests = row["proposals"]
    interrupted = stop in {"instrument_error", "interruption", "deadline"}
    if stop == "no_start":
        require(not replies and not requests, "Unopened trial with activity")
        return
    if stop == "deadline":
        require(row["elapsed_s"] == limit, "False deadline")
    if row["invalid"]:
        require(isinstance(row["invalid"], list) and all(isinstance(e, str) for e in row["invalid"]),
                "Invalid integrity report")
    if stop == "participant":
        require(len(replies) == len(requests) + 2, "Missing voluntary stop")
    elif interrupted:
        require(len(requests) <= len(replies) <= len(requests) + 1, "Inconsistent interruption")
    else:
        require(len(replies) == len(requests) + 1, "Missing feedback")
    final = row["elapsed_s"] + (row["close_s"] or 0)
    previous = 0
    for i, record in enumerate(replies):
        t = record["time"]
        require(math.isfinite(t) and previous <= t <= final, "Feedback outside window")
        require(record["late"] == (t >= limit), "Incorrect feedback cutoff")
        previous = t
        if i < len(requests):
            req = requests[i]
            at = req["submitted_s"]
            require(not record["late"] and t <= at <= row["elapsed_s"], "Invalid submission time")
            require(requests[i].get("index") == i + 1, "Request out of sequence")
            if "value" not in req:
                require(interrupted and i + 1 == len(requests) == len(replies)
                        and not {"panels", "evaluated_s", "cpu_s"}.intersection(req),
                        "Missing result for a completed proposal")
                continue
            when = req["evaluated_s"]
            require(at <= when <= final and when <= (replies[i + 1]["time"] if i + 1 < len(replies) else final),
                    "Evaluation outside request and feedback")
            require(req["value"] != 1000000 or i + 1 == len(requests), "Continued past training optimum")
    if row["plan"]["arm"] in {"frozen", "revised"} and not interrupted:
        calls = row.get("engine_calls", [])
        require(len(calls) == len(requests) + 1 and row.get("ledger_rounds") == len(requests),
                "Missing engine calls")
        for i, call in enumerate(calls):
            route = "engine/xfactor.py" if i else "engine/research"
            start = requests[i-1]["evaluated_s"] if i else 0
            require(call["route"] == route and call["exit"] == 0
                    and 0 <= call["wall_s"] <= replies[i]["time"] - start, "Inconsistent engine call")


def console(folder, rows):
    """Check the released bytes in trial order including every sampler and native feedback packet."""
    seeds = {task: training.verdict(training.training(task), "d")["panel_ppm"] for task in training.TASKS}
    with gzip.open(folder / "feedback.jsonl.gz", "rb") as stream:
        for row in rows:
            plan = row["plan"]
            proposals = row["proposals"]
            for i, event in enumerate(row["feedback"]):
                line = stream.readline(event["bytes"] + 1)
                require(len(line) == event["bytes"] + 1 and line.endswith(b"\n")
                        and digest(line[:-1]) == event["sha256"], "Wrong console message")
                record = json.loads(line)
                prompt = record["prompt"]
                require(len(prompt.encode()) == event["prompt_bytes"], "Incorrect prompt size")
                if i > len(proposals):
                    expected = "Retained the best public proposal."
                else:
                    result = proposals[i-1] if i else {
                        "expression": "d", "value": row["baseline"], "panels": seeds[plan["task"]]}
                    expected = bench.message(result["expression"], result["value"],
                                             [{"ppm": x} for x in result["panels"]], i)
                require(record["feedback"] == expected, "Different fitness feedback")
                closed = i + 1 == len(row["feedback"]) and row["stop"] in {"participant", "budget", "optimum"}
                require(record["closed"] is closed, "Incorrect closure")
                method = plan["arm"]
                require(bool(prompt) == (not closed and method in {"funsearch", "revised", "frozen"}),
                        "Unexpected method packet")
                if prompt and method in {"revised", "frozen"}:
                    request = json.loads(prompt)
                    require(request["remaining"] == plan["limit"] - i and not request.get("related"),
                            "Budget mismatch or transferred evidence")
        require(not stream.read(1), "Extra unrecorded console messages")
