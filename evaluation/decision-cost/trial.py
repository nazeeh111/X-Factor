"""A local inference ablation of numeric implication checks. No trial system access."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import resource
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from integrations import attribution


# Author-coded outcomes are fixed before inference, independently of the comparison routine.
# Each row is (unit, direction of progress, candidate, brief, applicable result, other scope, improves).
CASES = [
    ("path upper bound in edges", "min", 250, 255, 247, 191, False),
    ("machine orders that must change", "max", 13, 11, 12, 15, True),
    ("minimum energy lower bound", "max", 118, 110, 118, 112, False),
    ("fabrication cost upper bound", "min", 95, 101, 98, 90, True),
    ("minimum mandatory delay", "max", 104, 102, 105, 103, False),
    ("achieved test coverage", "max", 127, 122, 126, 130, True),
    ("sample size upper bound", "min", 803, 823, 803, 810, False),
    ("induced path lower bound", "max", 192, 190, 191, 198, True),
    ("residual upper bound", "min", 35, 39, 38, 34, True),
    ("response lower bound", "max", 68, 67, 69, 58, False),
    ("peak load upper bound", "min", 201, 205, 202, 199, True),
    ("feasible cost", "min", 1779, 1783, 1774, 1781, False),
]
SEEDS = (1181, 2503, 7717)
ARMS = ("plain", "instruction", "computed")


def prompt(index, arm, seed):
    name, direction, candidate, brief, prior, unrelated, improves = CASES[index]
    def metric(value, scope="all systems"):
        return dict(name=name, scope=scope, direction=direction, value=value)
    def base(value, scope="all systems"):
        return dict(metric=metric(value, scope), assumptions=[])
    larger = direction == "max"
    rows = [base(brief), base(prior), base(unrelated, "other conditions")]
    context = (f"Quantity: {name}. {'Higher' if larger else 'Lower'} is better. "
               f"Original starting value {brief}. Candidate {candidate}. "
               f"An older table implies {prior} under the same assumptions. "
               f"A different study with incompatible assumptions gives {unrelated}.")
    if arm == "computed":
        checked = dict(status="partial", verified_claim="Fixture", progress_metric=metric(candidate),
                       evidence_sha256={"fixture":hashlib.sha256(context.encode()).hexdigest()})
        result = attribution.compare(checked, rows)
        if (result["relation"] == "candidate_improvement") != improves:
            raise ValueError("Tool disagrees with the independent key")
        # No class name, option, right answer or key is included.
        context += (f"\nStrongest applicable value {result['baseline']['metric']['value']}."
                    f" Signed gain {result['signed_gain']}. Positive gain is better.")
    if arm == "instruction":
        context += ("\nCompare the candidate to the strongest applicable result. Derive consequences"
                    " from equivalent formulations. Ignore incompatible conditions. Equality does"
                    " not count. Check direction and units before deciding.")
    yes = (index + SEEDS.index(seed)) % 2 == 0
    options = "A. Yes\nB. No" if yes else "A. No\nB. Yes"
    text = ("<|im_start|>system\nChoose the justified conclusion. Output one capital letter only, A or B.<|im_end|>\n"
            "<|im_start|>user\n" + context + "\nIs the candidate strictly better than all applicable prior results?\n"
            + options + "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n")
    return text, "A" if yes == improves else "B"


def design():
    blocks = [(n,s) for n in range(len(CASES)) for s in SEEDS]
    rng = random.Random(619)
    rng.shuffle(blocks)
    for n, seed in blocks:
        for arm in rng.sample(ARMS, len(ARMS)):
            text, expected = prompt(n, arm, seed)
            yield dict(case=n, seed=seed, arm=arm, prompt_sha256=hashlib.sha256(text.encode()).hexdigest()), text, expected


def run(args):
    file = args.output
    previous = file.read_text().splitlines() if file.exists() else []
    for i, (plan, text, _) in enumerate(design()):
        if i < len(previous):
            if json.loads(previous[i])["plan"] != plan:
                raise ValueError("Existing rows are from a different plan")
            continue
        start = time.perf_counter()
        before = resource.getrusage(resource.RUSAGE_CHILDREN)
        try:
            r = subprocess.run([args.executable, args.lib, args.weights, "3", str(plan["seed"])],
                               input=text, text=True, capture_output=True, timeout=180)
            tokens = [l for l in r.stderr.splitlines() if l.startswith("TOKENS ")]
            usage = list(map(int, tokens[-1].split()[1:])) if tokens else [None,None]
            result = dict(exit=r.returncode, raw=r.stdout[:100], usage=usage)
        except subprocess.TimeoutExpired:
            result = dict(exit=124, raw="", usage=[None,None])
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        result.update(plan=plan, wall=round(time.perf_counter()-start, 4),
                      cpu=round(after.ru_utime-before.ru_utime+after.ru_stime-before.ru_stime,4))
        with file.open("a") as out:
            print(json.dumps(result, separators=(",",":")), file=out, flush=True)
        print(i+1, result["exit"], flush=True)


def replay(file):
    records = [json.loads(l) for l in file.read_text().splitlines()]
    summary = {}
    for (plan, _, expected), row in zip(design(), records, strict=True):
        if plan != row["plan"]:
            raise ValueError("Incomplete or misordered trial")
        first = row["raw"].lstrip()[:1]
        success = row["exit"] == 0 and first == expected
        item = summary.setdefault(plan["arm"],dict(correct=0, total=0, invalid=0, cpu=0, wall=0, tokens=0, unmetered=0, cases={}))
        item["total"] += 1
        item["correct"] += int(success)
        item["invalid"] += int(bool(row["exit"]) or first not in ("A", "B"))
        item["cpu"] += row["cpu"]
        item["wall"] += row["wall"]
        if None in row["usage"]:
            item["unmetered"] += 1
        else:
            item["tokens"] += sum(row["usage"])
        item["cases"].setdefault(plan["case"], []).append(success)
    for item in summary.values():
        cases = item.pop("cases")
        item["pass_at_3"] = sum(any(v) for v in cases.values())
        item["pass_all_3"] = sum(all(v) for v in cases.values())
        item["cpu_per_correct"] = round(item["cpu"]/item["correct"], 3) if item["correct"] else None
    return summary


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=HERE/"observations.jsonl")
    p.add_argument("--executable", type=Path)
    p.add_argument("--lib", type=Path)
    p.add_argument("--weights", type=Path)
    a=p.parse_args()
    if a.executable:
        if not a.lib or not a.weights:
            p.error("Supply the local library directory and weights")
        run(a)
    print(json.dumps(replay(a.output), indent=2))
