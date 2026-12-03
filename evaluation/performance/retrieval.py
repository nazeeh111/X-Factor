#!/usr/bin/env python3
"""Compare fresh 'next' requests and repeated retrieval over synthetic peer runs."""
import argparse
import cProfile
import hashlib
import json
from pathlib import Path
import platform
import pstats
import random
import statistics
import subprocess
import sys
import tempfile
import time

REPO = Path(__file__).resolve().parents[2]
REVISION = "08be2d039523bd4097519575ed1657d1397cd4f0"
MODULE = Path("integrations/prior_findings.py")
QUERY = "Determine the parity obstruction for cubic lattice cells under rotation"
TOPICS = (
    ("parity", "lattice", "basis", "extension", "index"),
    ("rotation", "cubic", "cells", "diameter", "graph"),
    ("integral", "variety", "cycles", "torsion", "cycle"),
    ("covering", "surface", "cells", "ramification", "genus"),
    ("compactness", "spectrum", "Sobolev", "projection", "space"),
    ("symmetric", "tensor", "obstruction", "parity", "decomposition"),
)
WORDS = (
    "witness rank residual bound image kernel quotient condition finite reduction "
    "explicit relation admissible boundary stratum trace conjugate representative "
    "iterate translate extension degree group leading support characteristic"
).split()


def json_write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


def corpus(parent, run_count, attempts, observation_chars):
    rng = random.Random(180135)
    parent.mkdir()
    for number in range(run_count):
        root = parent / f"peer-{number:04d}"
        root.mkdir()
        topic = TOPICS[number % len(TOPICS)]
        records = []
        for attempt in range(attempts):
            terms = rng.sample(topic + TOPICS[(number + 3) % len(TOPICS)], 4)
            detail = f"Checked case {number}/{attempt} involving {' '.join(terms)}. "
            detail += " ".join(rng.choices(WORDS, k=55))
            response = {
                "claim": detail[:100], "strategy": "Swap to equivalent input basis.",
                "sources": [{"url": "https://example.org/fixture", "label": str(attempt)}],
            }
            check = {"status": ("partial", "unresolved", "conditional", "verified")[attempt % 4],
                     "detail": detail}
            if attempt % 8 == 5 and observation_chars:
                response["tool_call"] = {"name": "trace", "input": {"case": attempt}}
                check["observation"] = {"trace": "boundary;rank;index\n" * (observation_chars // 20)}
            records.append({"response": response, "check": check})
        goal = f"Prove the {' '.join(topic)} conjecture for family {number}."
        state = {"objective": goal, "config": {}, "history": records}
        if number % 29 == 0:
            state["config"]["memory"] = False
        if number % 19 == 0:
            state["configuration_history"] = [{"config": {"memory": False}}]
        if number % 11 == 0:
            state["rechecks"] = [{"attempt": 1, "check": {"status": "unresolved", "detail": "Superseded"}}]
        json_write(root / "state.json", state)
    (parent / "broken").mkdir()
    (parent / "broken" / "state.json").write_text("incomplete", encoding="utf-8")
    (parent / "linked").symlink_to(parent / "peer-0001", target_is_directory=True)
    run = parent / "active"
    run.mkdir()
    return run


def baseline_source(path):
    return subprocess.check_output(["git", "show", f"{REVISION}:{path.as_posix()}"], cwd=REPO)


def engines(parent):
    paths = [Path("xfactor.py"), Path("research_policy.py"), MODULE]
    paths += [Path("integrations", name) for name in ("learning.py", "observations.py", "three_cubes.py")]
    reference = {path: baseline_source(path) for path in paths}
    directories = {}
    hashes = {}
    for label in ("baseline", "current"):
        engine = parent / label
        (engine / "integrations").mkdir(parents=True)
        for path in paths:
            data = (REPO / path).read_bytes() if label == "current" and path == MODULE else reference[path]
            (engine / path).write_bytes(data)
            if path == MODULE:
                hashes[label] = hashlib.sha256(data).hexdigest()
        directories[label] = engine
    return directories, hashes


def active_state(run):
    return {"objective": QUERY, "id": "perf", "config": {"live_research": True}, "cwd": str(run),
            "steps": 8, "history": [], "pending": None, "status": "active", "learning": "off"}


def working(engine, run, iterations, profile):
    sys.path.insert(0, str(engine))
    from xfactor import context

    state = active_state(run)
    expected = context(run, state)
    times = []
    for _ in range(iterations):
        started = time.perf_counter_ns()
        actual = context(run, state)
        times.append((time.perf_counter_ns() - started) / 1e6)
        if actual != expected:
            raise RuntimeError("repeated retrieval changed the packet")
    result = {"ms": times, "related": expected}
    if profile:
        profiler = cProfile.Profile()
        profiler.runcall(context, run, state)
        stats = pstats.Stats(profiler)
        result["top_calls"] = [
            {"call": label[2], "calls": call_count, "self_ms": round(self_s * 1000, 3)}
            for label, (_, call_count, self_s, _, _) in
            sorted(stats.stats.items(), key=lambda row: row[1][2], reverse=True)[:8]
        ]
    print(json.dumps(result))


def summary(samples):
    return {"samples_ms": [round(sample, 3) for sample in samples],
            "median_ms": round(statistics.median(samples), 3)}


def timer(command):
    started = time.perf_counter_ns()
    process = subprocess.run(command, capture_output=True, timeout=30)
    if process.returncode:
        raise RuntimeError(process.stderr.decode(errors="replace"))
    return (time.perf_counter_ns() - started) / 1e6, process.stdout


def compare(directories, run, iterations, profile):
    fresh = {label: [] for label in directories}
    expected = None
    for number in range(iterations + 1):
        order = list(directories)
        if number % 2:
            order.reverse()
        for label in order:
            json_write(run / "state.json", active_state(run))
            elapsed, output = timer([sys.executable, str(directories[label] / "xfactor.py"), "next", str(run)])
            packet = json.loads(output)
            if expected is None:
                expected = packet
            if expected != packet:
                raise RuntimeError("fresh next packets differ")
            if number:
                fresh[label].append(elapsed)

    results = {}
    for label, engine in directories.items():
        command = [sys.executable, __file__, "--worker", str(engine), str(run),
                   "--iterations", str(iterations)]
        if profile:
            command.append("--profile")
        _, output = timer(command)
        result = json.loads(output)
        if expected["related"] != result["related"]:
            raise RuntimeError("repeated context results differ from fresh next")
        results[label] = {"fresh_next": summary(fresh[label]), "warm_context": summary(result["ms"])}
        if profile:
            results[label]["warm_context"]["profile"] = result["top_calls"]
    fingerprint = hashlib.sha256(json.dumps(expected["related"], sort_keys=True).encode()).hexdigest()
    return {"related_sha256": fingerprint, "results": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=9)
    parser.add_argument("--profile", action="store_true")
    parser.add_argument("--worker", nargs=2, metavar=("ENGINE", "RUN"), type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        working(*args.worker, args.iterations, args.profile)
        return
    if args.iterations < 1:
        parser.error("iterations must be positive")
    artifact = {
        "baseline_revision": REVISION, "input_kind": "seeded synthetic peer run snapshots",
        "platform": platform.platform(), "python": platform.python_version(), "cases": {},
    }
    validation = REPO / ".validation"
    validation.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="retrieval-", dir=validation) as folder:
        parent = Path(folder)
        directories, artifact["implementations_sha256"] = engines(parent)
        for name, runs, attempts, trace in (("small", 24, 10, 0), ("large", 240, 24, 0),
                                             ("large_with_traces", 240, 24, 8192)):
            run = corpus(parent / name, runs, attempts, trace)
            result = compare(directories, run, args.iterations, args.profile)
            state_bytes = sum(path.stat().st_size for path in run.parent.glob("peer-*/state.json"))
            artifact["cases"][name] = dict(peer_runs=runs, attempts_per_run=attempts,
                                           state_bytes=state_bytes, **result)
    print(json.dumps(artifact, indent=2))


if __name__ == "__main__":
    main()
