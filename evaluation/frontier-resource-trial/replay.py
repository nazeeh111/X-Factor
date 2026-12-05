"""Check every accepted witness with an independent grid-based integer replay."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from fractions import Fraction
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = {"K12": "A", "P86": "A", "V41": "B", "Q57": "B", "R15": "C", "N74": "C"}


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def score(fixture, witness):
    side = fixture["side"]
    clean = [set(range(side)) for _ in range(side)]
    for cx, cy, radius in fixture["obstacles"]:
        for x in range(max(0, cx - radius), min(side, cx + radius + 1)):
            dy = isqrt(radius**2 - (cx-x)**2)
            clean[x].difference_update(range(cy-dy, cy+dy+1))
    points = witness["points"]
    assert len(points) == fixture["count"]
    for x, y in points:
        assert type(x) is int and type(y) is int
        assert 0 <= x < side and y in clean[x]
        clean[x].remove(y)
    points = sorted(points)
    best = 2 * side**2
    for i, (x, y) in enumerate(points):
        for u, v in points[i+1:]:
            dx = (u-x)**2
            if dx >= best:
                break
            best = min(best, dx + (v-y)**2)
    assert witness.get("score", best) == best
    return best


def check_common_bound():
    # Disjoint disks with squared separation 357 would have too much area.
    root_upper = Fraction(18895, 1000)
    pi_lower = Fraction(31415, 10000)
    # Machin's formula and alternating arctangent series give the rational bound.
    x = Fraction(1, 5)
    atan_lower = x - x**3 / 3 + x**5 / 5 - x**7 / 7
    assert 16 * atan_lower - Fraction(4, 239) > pi_lower
    assert root_upper ** 2 > 357
    assert 45 * pi_lower * Fraction(357, 4) > 95 ** 2 + 190 * root_upper


def summarize():
    check_common_bound()
    results = {}
    for label, case in CASES.items():
        instance = HERE / "instances" / case
        fixture = load(instance / "instance.json")
        assert (fixture["side"], fixture["count"]) == (96, 46)
        baseline = score(fixture, load(instance / "incumbent.json"))
        record = HERE / "records" / label
        accepted = []
        for folder in sorted((record / "checkpoints").iterdir()):
            receipt, answer = load(folder / "receipt.json"), folder / "answer.json"
            found = score(fixture, load(answer))
            assert found == receipt["score"] and digest(answer) == receipt["answer_sha256"]
            assert 0 <= receipt["elapsed"] <= 240
            accepted.append((receipt["elapsed"], found))
        cpu_log = record / "source/cpu.jsonl"
        metered = [json.loads(line) for line in cpu_log.read_text().splitlines()] if cpu_log.is_file() else []
        cpu = round(sum(row["user"] + row["system"] for row in metered), 4)
        if not accepted:
            results[label] = dict(baseline=baseline, status="no eligible witness", cpu=cpu)
            continue
        best = max(s for _, s in accepted)
        results[label] = dict(
            baseline=baseline, best=best, improvement=best-baseline, checkpoints=accepted,
            first_witness=accepted[0][0],
            first_improvement=next((t for t, s in accepted if s > baseline), None),
            first_best=next(t for t, s in accepted if s == best),
            final_seal=accepted[-1][0], cpu=cpu,
        )
    return results


def native_smoke():
    from replication.prepare import smoke, stage

    with tempfile.TemporaryDirectory(prefix="frontier-native-replay-") as temp:
        desk = Path(temp)
        stage(desk, candidate=False)
        subprocess.run([sys.executable, "-B", str(HERE / "restore_runtime.py"),
                        "--out", str(desk / "engine")], check=True)
        checkpoints = (HERE / "records/N74/checkpoints").glob("*/receipt.json")
        best = max(checkpoints, key=lambda path: load(path)["score"])
        shutil.copy2(best.parent / "answer.json", desk / "incumbent.json")
        smoke(desk)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--native-smoke", action="store_true", help="Also replay the clean adapter with the packaged runtime")
    args = cli.parse_args()
    observed = json.loads(json.dumps(summarize()))
    assert observed == load(HERE / "results.json")
    for path in (HERE / "records").rglob("*"):
        if path.is_file():
            raw = path.read_bytes()
            assert b"/Users/" not in raw and b"/.codex/visualizations/" not in raw, path.relative_to(HERE)
    for label in CASES:
        record = HERE / "records" / label
        publication = record / "publication.json"
        if publication.is_file():
            for path, files in load(publication).items():
                assert digest(record / path) == files["published_sha256"], path
    print(json.dumps(observed, indent=2))
    if args.native_smoke:
        native_smoke()
