"""Recompute every public decision before opening the registered evaluation population."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re

import bench
import outcome
import training
from report import aggregate

HERE = Path(__file__).resolve().parent


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def validate(receipts):
    require([x["plan"] for x in receipts] == bench.matrix(), "Every scheduled trial is required")
    for row in receipts:
        plan = row["plan"]
        require(row["state"] == "sealed" and row["inference_tokens"] is None, "Unknown receipt")
        stop = row["stop"]
        require(stop in {"budget", "optimum", "deadline", "participant", "missing_request",
                         "instrument_error", "interruption", "no_start"}, "Unknown stop")
        if stop == "budget":
            require(len(row["proposals"]) == plan["limit"], "Incomplete budget")
        if stop == "no_start":
            require(not row["proposals"] and row["elapsed_s"] == 0, "False non-start")
        if stop == "interruption":
            require(row["elapsed_s"] == plan["seconds"] and row["invalid"], "Lost integrity")
        for key in ("setup_s", "setup_cpu", "elapsed_s", "wait_s", "close_s", "cpu_s"):
            if row.get(key) is None and stop == "interruption":
                continue
            v = row[key]
            require(math.isfinite(v) and v >= 0, "Unmeasured cost")
        if stop != "no_start":
            require(row["utc_ns"] > 0, "Missing opening clock")
        for name in ("ask.py", "priority.py", "training.py", "panels.py", "training.json"):
            require(row["materials"].get(name) == digest((HERE/name).read_bytes()), "Wrong inputs")
        spec = f"Task {plan['task']}. L = {training.TASKS[plan['task']]}.\n\n"
        task = spec.encode() + (HERE/"question.txt").read_bytes()
        require(row["materials"]["task.txt"] == digest(task), "Different participant question")
        last = 0
        for n, rec in enumerate(row["feedback"]):
            require(rec["index"] == n and last <= rec["time"], "Disordered feedback")
            require(0 <= rec["prompt_bytes"] <= rec["bytes"], "Bad byte length")
            require(re.fullmatch("[0-9a-f]{64}", rec["sha256"]), "Invalid feedback digest")
            if rec["time"] >= plan["seconds"]:
                require(rec["late"], "Missed a late reply")
            last = rec["time"]
        for i, proposal in enumerate(row["proposals"]):
            require(i < len(row["feedback"]) and row["feedback"][i]["time"] <= proposal["submitted_s"],
                    "Submission before feedback")
            if "value" in proposal:
                require(proposal["evaluated_s"] >= proposal["submitted_s"], "Invalid evaluation time")
        if stop == "optimum":
            require(row["proposals"][-1]["value"] == 1000000, "False optimum")


def select(folder):
    rows = read(folder/"receipts.json")
    validate(rows)
    choices, expressions = outcome.public_choices(rows)
    require(choices == read(folder/"decisions.json"), "Public choices changed")
    return rows, choices, expressions


def evaluate(rows, choices, expressions, seed):
    population = {}
    for task, loss in training.TASKS.items():
        print(task, len(expressions[task]), "distinct public incumbents", flush=True)
        population[task] = outcome.population(seed, 48, loss, expressions[task])
    data = outcome.sample(rows, choices, population)
    return dict(held_out=population, trials=data, summary=aggregate(data))


def population_seed(raw, pins):
    require(digest(raw) == pins["hidden_commitment"], "Holdout commitment failed")
    require(raw.endswith(b"\n") and raw.count(b"\n") == 1, "Seed format")
    seed = raw[:-1].decode()
    require(seed not in ("", "development", training.SEED), "Reused population")
    return seed


def replay(folder, *, generate=False):
    pins = bench.verify()
    rows, choices, expressions = select(folder)
    print("Public selection verified for all", len(rows), "trials", flush=True)
    seed = population_seed((folder/"seed.txt").read_bytes(), pins)
    result = evaluate(rows, choices, expressions, seed)
    target = folder/"scores.json"
    if generate:
        with target.open("x") as out:
            json.dump(result, out, indent=2, sort_keys=True)
            out.write("\n")
    else:
        require(result == read(target), "Published score differs from replay")
    print("Exact agreement on every selected step, adversarial value and optimum.")
    for task, data in result["summary"].items():
        print(task, {k: round(v["final_ppm"], 1) for k, v in data["arms"].items()})
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--new", type=Path, metavar="DIR", help="Score a separate sealed archive once")
    args = parser.parse_args()
    replay(args.new or HERE/"results", generate=args.new is not None)
