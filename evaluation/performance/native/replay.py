#!/usr/bin/env python3
"""Cross-check and time Python and an optional Rust cube exchange verifier."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import platform
import random
import shutil
from statistics import median
import subprocess
import sys
import tempfile
from time import perf_counter_ns

from exchange import cube, edge_id

HERE = Path(__file__).resolve().parent
PUBLIC_SHA256 = "217065d6ba028419f699e1088105ba0e42bbe88332d79c4df24fce0202574b54"
PERFECT_Q4_MISSING = frozenset((0, 10, 15, 19, 21, 33, 38, 56))


def direct_squares(dimension):
    """Construct the four edges of each face by its bottom vertex and two axes."""
    for vertex in range(1 << dimension):
        for first, second in combinations(range(dimension), 2):
            x, y = 1 << first, 1 << second
            if vertex & (x | y) == 0:
                yield frozenset((vertex * dimension + first, vertex * dimension + second,
                                 (vertex ^ x) * dimension + second, (vertex ^ y) * dimension + first))


def brute_oracle(dimension, radius, present):
    """Exhaustively test small cases without blocker inversion or joint pruning."""
    tiles = tuple(direct_squares(dimension))
    missing = sorted(set(cube(dimension)) - present)
    result = {}
    for name, add_count in (("equal", radius), ("improving", radius + 1)):
        count = 0
        first = None
        additions = list(combinations(missing, add_count))
        for removed in combinations(sorted(present), radius):
            surviving = present.difference(removed)
            for added in additions:
                graph = surviving.union(added)
                if not any(square <= graph for square in tiles):
                    count += 1
                    if first is None:
                        first = [list(removed), list(added)]
        result[name + "_subsets"] = count
        result["first_" + name] = first
    return result


def greedy(dimension):
    rng = random.Random(3369)
    incident = cube(dimension)
    order = list(incident)
    rng.shuffle(order)
    selected = set()
    for edge in order:
        if not any(all(other in selected for other in square) for square in incident[edge]):
            selected.add(edge)
    return selected


def lift_q4(dimension, base):
    """Repeat the degree-three Q4 graph and alternate new edges by parity."""
    selected = set()
    for edge in cube(dimension):
        vertex, axis = divmod(edge, dimension)
        if axis < 4:
            if edge_id(vertex & 15, axis, 4) in base:
                selected.add(edge)
        elif (vertex & ((1 << axis) - 1)).bit_count() % 2 == 0:
            selected.add(edge)
    return selected


def write_dense(path, dimension, selected):
    lines = []
    for key in sorted(selected):
        vertex, axis = divmod(key, dimension)
        lines.append(f"{vertex} {vertex ^ (1 << axis)}\n")
    path.write_text("".join(lines), encoding="ascii")


def normalize_public(source, destination):
    data = source.read_bytes()
    if sha256(data).hexdigest() != PUBLIC_SHA256:
        raise ValueError("public incumbent SHA-256 mismatch")
    original = json.loads(data)["edges"]
    if len(original) != 683:
        raise ValueError("public incumbent must contain 683 edges")
    dense = set()
    for u, v in original:
        if type(u) is not int or type(v) is not int or not 0 <= min(u, v) <= max(u, v) < 256:
            raise ValueError("invalid public endpoint")
        difference = u ^ v
        if difference.bit_count() != 1:
            raise ValueError("nonadjacent public endpoints")
        dense.add(edge_id(u, difference.bit_length() - 1, 8))
    if len(dense) != len(original):
        raise ValueError("duplicate public edge")
    write_dense(destination, 8, dense)


def timed(command):
    started = perf_counter_ns()
    process = subprocess.run(command, capture_output=True, text=True, timeout=90)
    return process, (perf_counter_ns() - started) / 1e6


def execute(command):
    process, ms = timed(command)
    if process.returncode:
        raise RuntimeError(f"{command[0]} exited {process.returncode}: {process.stderr}")
    return process.stdout, ms


def series(samples):
    return {"median_ms": round(median(samples), 6), "samples_ms": [round(x, 6) for x in samples]}


def replay(engines, args, iterations, expected=None):
    result = None
    samples = {name: [] for name in engines}
    for i in range(iterations):
        order = list(engines)
        if i % 2:
            order.reverse()
        for engine in order:
            stdout, elapsed = execute([*engines[engine], *args])
            candidate = json.loads(stdout)["result"]
            if result is not None and candidate != result:
                raise RuntimeError(f"fresh process result mismatch for {engine}")
            result = candidate
            samples[engine].append(elapsed)
    warm = {}
    for engine, command in engines.items():
        stdout, _ = execute([*command, *args, str(iterations + 1)])
        repeated = json.loads(stdout)
        if repeated["result"] != result:
            raise RuntimeError(f"same-process result mismatch for {engine}")
        warm[engine] = repeated["solve_ms"][1:]
    if expected and any(result[field] != value for field, value in expected.items()):
        raise RuntimeError("independent small-cube enumeration disagrees")
    return {
        "result": result,
        "independent_full_enumeration": expected is not None,
        "fresh_process": {engine: series(times) for engine, times in samples.items()},
        "same_process": {engine: series(times) for engine, times in warm.items()},
    }


def cold_rust(rustc, root, args):
    samples = []
    for number in range(3):
        binary = root / f"cold-exchange-{number}"
        started = perf_counter_ns()
        execute([rustc, "--edition=2021", "-O", str(HERE / "exchange.rs"), "-o", str(binary)])
        execute([str(binary), *args])
        samples.append((perf_counter_ns() - started) / 1e6)
    return series(samples)


def reject_controls(engines, root):
    controls = {
        "square": (2, 1, "0 1\n0 2\n1 3\n2 3\n", "input contains a square"),
        "duplicate": (2, 1, "0 1\n1 0\n", "duplicate edge"),
        "nonadjacent": (2, 1, "0 3\n", "endpoints must be adjacent cube vertices"),
        "missing_invariant": (2, 1, "0 1\n", "some absent edge has fewer blockers"),
    }
    for name, (dimension, radius, text, reason) in controls.items():
        path = root / (name + ".edges")
        path.write_text(text, encoding="ascii")
        for engine, command in engines.items():
            process, _ = timed([*command, str(dimension), str(radius), str(path)])
            if process.returncode != 1 or process.stdout or reason not in process.stderr:
                raise RuntimeError(f"{engine} did not reject {name} as expected: {process.stderr}")
    return list(controls)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=11)
    parser.add_argument("--rustc", default="rustc")
    parser.add_argument("--python-only", action="store_true")
    parser.add_argument("--public-case", type=Path, help="Run the pinned Q8 scientific exchange")
    args = parser.parse_args()
    if args.iterations < 1:
        parser.error("iterations must be positive")
    engines = {"python": [sys.executable, str(HERE / "exchange.py")]}
    results = {"environment": {"platform": platform.platform(), "python": sys.version.split()[0]},
               "source_sha256": {name: sha256((HERE / name).read_bytes()).hexdigest()
                                 for name in ("exchange.py", "exchange.rs", "replay.py")},
               "cases": {}}
    validation = HERE.parents[2] / ".validation"
    validation.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="native-exchange-", dir=validation) as folder:
        root = Path(folder)
        if not args.python_only:
            rustc = shutil.which(args.rustc)
            if rustc is None:
                parser.error("rustc not found, supply --rustc PATH or use --python-only")
            binary = root / "exchange"
            rust_version, _ = execute([rustc, "--version"])
            results["environment"]["rustc"] = rust_version.strip()
            _, results["compile_ms"] = execute(
                [rustc, "--edition=2021", "-O", str(HERE / "exchange.rs"), "-o", str(binary)])
            engines["rust"] = [str(binary)]
        results["invalid_controls"] = reject_controls(engines, root)

        small = set(cube(4)).difference(PERFECT_Q4_MISSING)
        fixtures = (("synthetic_q4_radius_3", 4, 3, small),
                    ("synthetic_q8_radius_1", 8, 1, greedy(8)),
                    ("synthetic_q8_radius_3", 8, 3, lift_q4(8, small)))
        for name, dimension, radius, selected in fixtures:
            path = root / (name + ".edges")
            write_dense(path, dimension, selected)
            expected = brute_oracle(dimension, radius, selected) if dimension == 4 else None
            command_args = [str(dimension), str(radius), str(path)]
            case = replay(engines, command_args, args.iterations, expected)
            if dimension == 8 and radius == 3 and "rust" in engines:
                case["compile_and_first_run"] = cold_rust(rustc, root, command_args)
            results["cases"][name] = case
        if args.public_case:
            path = root / "public.edges"
            normalize_public(args.public_case, path)
            results["public_source_sha256"] = PUBLIC_SHA256
            command_args = ["8", "3", str(path)]
            case = replay(engines, command_args, args.iterations)
            if "rust" in engines:
                case["compile_and_first_run"] = cold_rust(rustc, root, command_args)
            results["cases"]["public_q8_radius_3"] = case
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
