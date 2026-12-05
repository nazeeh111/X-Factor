#!/usr/bin/env python3
"""Compare complete cube-search observations, including the native process boundary."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import platform
from statistics import median
import subprocess
import sys
import tempfile
from time import perf_counter_ns
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
INTEGRATIONS = ROOT / "integrations"
sys.path.insert(0, str(INTEGRATIONS))
from cube_search import search


def measured(operation):
    start = perf_counter_ns()
    value = operation()
    return round((perf_counter_ns() - start) / 1e6, 3), value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=11)
    parser.add_argument("--rustc", default="rustc")
    args = parser.parse_args()
    if args.iterations < 1:
        parser.error("iterations must be positive")
    source = INTEGRATIONS / "cube_search.rs"
    adapter = INTEGRATIONS / "cube_search.py"
    result = {"platform": platform.platform(), "python": platform.python_version(),
              "rustc": subprocess.check_output([args.rustc, "--version"], text=True).strip(),
              "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (adapter, source)},
              "cases": {}}
    scratch = ROOT / ".validation"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cube-search-", dir=scratch) as folder:
        binary = str(Path(folder) / "cube-search")
        compile_ms, _ = measured(lambda: subprocess.run(
            [args.rustc, "--edition=2021", "-O", "-D", "warnings", str(source), "-o", binary], check=True))
        result["compile_ms"] = compile_ms
        cases = (("full_r500", 42, 500, 501501), ("full_r50", 42, 50, 5151),
                 ("first_pair_r500", -375000000, 500, 1))
        for case, target, radius, pairs in cases:
            packet = {"objective": f"Sum of three cubes for {target}", "input": {"radius": radius}}
            wire = json.dumps(packet).encode()
            samples = {phase: {backend: [] for backend in ("rust", "python")}
                       for phase in ("fresh_adapter", "warm_adapter")}
            expected = None
            for phase, engines in samples.items():
                for i in range(args.iterations + 1):
                    for name in (engines if i % 2 == 0 else reversed(engines)):
                        with patch.dict(os.environ, X_FACTOR_CUBE_SEARCH_BIN=binary if name == "rust" else ""):
                            if phase == "fresh_adapter":
                                elapsed, raw = measured(lambda: subprocess.check_output(
                                    [sys.executable, adapter], input=wire))
                                observation = json.loads(raw)
                            else:
                                elapsed, observation = measured(lambda: search(packet))
                        if expected is None:
                            expected = observation
                        if observation != expected or observation["pairs_checked"] != pairs:
                            raise RuntimeError("different or incomplete cube-search observation")
                        if i:
                            engines[name].append(elapsed)
                        elif case == "full_r500" and phase == "fresh_adapter" and name == "rust":
                            result["compile_and_first_observation_ms"] = round(compile_ms + elapsed, 3)
            medians = {phase: {k: median(v) for k, v in engines.items()} for phase, engines in samples.items()}
            saved = medians["fresh_adapter"]["python"] - medians["fresh_adapter"]["rust"]
            record = dict(target=target, observation=expected, samples_ms=samples, median_ms=medians)
            if case == "full_r500":
                # One build and first adapter invocation, then ordinary fresh-process calls.
                overhead = result["compile_and_first_observation_ms"] - medians["fresh_adapter"]["rust"]
                record["cold_break_even_calls"] = max(1, math.ceil(overhead / saved)) if saved > 0 else None
            result["cases"][case] = record
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
