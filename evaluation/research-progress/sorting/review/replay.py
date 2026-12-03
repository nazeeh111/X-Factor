"""Independently replay the width-14 fixed-prefix decision and its controls."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
BASELINE = HERE.parent / "baseline.json"
WIDTH = 14
COUNT = 1 << WIDTH
PAIRS = tuple(combinations(range(WIDTH), 2))


def columns(words):
    """Pack each wire across all inputs, one bit per input."""
    return [
        int.from_bytes(
            bytes(
                sum(((words[offset + bit] >> wire) & 1) << bit for bit in range(8))
                for offset in range(0, COUNT, 8)
            ),
            "little",
        )
        for wire in range(WIDTH)
    ]


def run(gates, input_columns):
    values = input_columns.copy()
    for i, j in gates:
        left, right = values[i], values[j]
        values[i] = left & right
        values[j] = left | right
    return values


def image(values):
    wire_bytes = [value.to_bytes(COUNT // 8, "little") for value in values]
    return {
        sum(((wire[index // 8] >> (index % 8)) & 1) << i
            for i, wire in enumerate(wire_bytes))
        for index in range(COUNT)
    }


def failures(result, target):
    wrong = 0
    for actual_wire, target_wire in zip(result, target):
        wrong |= actual_wire ^ target_wire
    return [index for index in range(COUNT) if (wrong >> index) & 1]


def decide(executable, rows, budget):
    result = subprocess.run(
        [executable], input=f"{budget}\n" + " ".join(map(str, sorted(rows))) + "\n",
        text=True, check=True, capture_output=True,
    )
    summary, *gates = result.stdout.splitlines()
    print(summary, flush=True)
    return summary.startswith("found=1 "), [tuple(map(int, gate.split())) for gate in gates]


def replacement_score(gates, sources, targets):
    minimum = COUNT
    checked = 0
    for dropped in range(len(gates)):
        shortened = gates[:dropped] + gates[dropped + 1:]
        state = sources[:]
        for position, existing in enumerate(shortened):
            tail = shortened[position + 1:]
            for pair in PAIRS:
                if pair == existing:
                    continue
                result = run(tail, run([pair], state))
                wrong = 0
                for actual_wire, target_wire in zip(result, targets):
                    wrong |= actual_wire ^ target_wire
                minimum = min(minimum, wrong.bit_count())
                checked += 1
            state = run([existing], state)
    return checked, minimum


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", action="store_true",
                        help="Replay all 229,500 single deletion/replacement choices.")
    parser.add_argument("--public-seed", type=Path,
                        help="Optional pinned prior-work JSON to compare comparator multisets.")
    opts = parser.parse_args()

    data = json.loads(BASELINE.read_text())
    assert data["width"] == WIDTH
    gates = [tuple(pair) for pair in data["comparators"]]
    assert len(gates) == 51 and all(pair in PAIRS for pair in gates)
    sources = columns(list(range(COUNT)))
    targets = columns([COUNT - (1 << (WIDTH - value.bit_count()))
                       for value in range(COUNT)])
    assert not failures(run(gates, sources), targets)
    print("Published 51-gate control passes every binary input.", flush=True)

    original = gates[:35]
    original_image = image(run(original, sources))
    reordered_image = image(run(original[1:] + original[:1], sources))
    assert len(original_image) == 65 and len(reordered_image) == 79
    assert original_image < reordered_image
    print("Strict output containment: 65 of 79 outputs.", flush=True)

    deletion_failures = [
        failures(run(gates[:index] + gates[index + 1:], sources), targets)
        for index in range(len(gates))
    ]
    best = min(map(len, deletion_failures))
    assert best == len(deletion_failures[33]) == 6
    print(f"Best single deletion: six failed input masks {deletion_failures[33]}.",
          flush=True)

    random_prefix_completion = original + [(0, 13)] * 15
    if opts.public_seed:
        public = list(map(tuple, json.loads(opts.public_seed.read_text())["net"]))
        assert len(public) == 51 and not failures(run(public, sources), targets)
        for label, candidate in (
            ("published baseline", gates),
            ("fixed prefix then 15 (0,13) gates", random_prefix_completion),
        ):
            novel = Counter(candidate) - Counter(public)
            print(f"Pairs in {label} in excess of public seed: {sum(novel.values())}.",
                  flush=True)
    if opts.local:
        count, minimum = replacement_score(gates, sources, targets)
        assert (count, minimum) == (229500, 6)
        print(f"Single deletion then replacement: {count} choices, best {minimum}.",
              flush=True)

    with TemporaryDirectory(dir=HERE) as staging:
        executable = Path(staging) / "decide"
        subprocess.run(["c++", "-O3", "-std=c++17", HERE / "decide.cpp", "-o", executable],
                       check=True)
        one = {1}
        assert decide(executable, one, 0) == (False, [])
        feasible, suffix = decide(executable, one, 1)
        assert feasible and suffix == [(0, 13)]

        for prefix in (35, 36, 37, 38):
            after_prefix = image(run(gates[:prefix], sources))
            assert decide(executable, after_prefix, 50 - prefix) == (False, [])
        feasible, suffix = decide(executable, original_image, 16)
        assert feasible and len(suffix) == 16
        assert not failures(run(original + suffix, sources), targets)
        print("Search-produced 51-gate control passes all 16,384 binary inputs.", flush=True)


if __name__ == "__main__":
    main()
