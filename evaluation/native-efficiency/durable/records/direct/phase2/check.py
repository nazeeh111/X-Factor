"""Verify saved artifacts using modular offset sets and discrete-time propagation."""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def around(mark, radius, modulus):
    return {(mark + delta) % modulus for delta in range(-radius, radius + 1)}


def reconstruct(data):
    m = data["modulus"]
    future = data["settings"]
    obs = data["observations"]
    target = data["target_tick"]
    last = max([target, *future, *(t for t, _, _ in obs)])
    modes = {str(c): 0 for c in data["accelerations"]}
    buckets = {t: [0] * m for t in future}
    triples, marks = set(), set()
    for c in data["accelerations"]:
        for v in data["rates"]:
            offsets = [0]
            step = v
            for _ in range(last):
                offsets.append((offsets[-1] + step) % m)
                step += c
            starts = set(range(m))
            for t, mark, radius in obs:
                starts &= around(mark - offsets[t], radius, m)
            modes[str(c)] += len(starts)
            for p in starts:
                triples.add((p, v, c))
                marks.add((p + offsets[target]) % m)
                for t in future:
                    for outcome in around(p + offsets[t], data["measurement_error"], m):
                        buckets[t][outcome] += 1
    peaks = {str(t): max(counts) for t, counts in buckets.items()}
    best = next(t for t in sorted(future) if peaks[str(t)] == min(peaks.values()))
    answer = dict(count=len(triples), mode_counts=modes, forecast=sorted(marks),
                  worst_survivors=peaks, best_tick=best)
    return answer, [list(x) for x in sorted(triples)], buckets


def validate(path, expected):
    actual = json.loads(path.read_text())
    if json.dumps(actual, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise ValueError(f"{path.name} differs from the independent reconstruction")


def main():
    data = json.loads((HERE / "observations.json").read_text())
    update = json.loads((HERE / "update.json").read_text())
    data["observations"].append(update["observation"])
    expected, triples, buckets = reconstruct(data)
    validate(HERE / "feasible_triples.json", triples)
    validate(Path(sys.argv[1]) if sys.argv[1:] else HERE / "answer.json", expected)
    # A researcher could correctly minimize the survivor count but forget the tie rule.
    best = expected["best_tick"]
    tied = [t for t, counts in buckets.items()
            if t != best and max(counts) == max(buckets[best])]
    wrong = (dict(expected, best_tick=tied[0]) if tied
             else dict(expected, count=expected["count"] + 1))
    with tempfile.TemporaryDirectory() as directory:
        mutant = Path(directory) / "answer.json"
        mutant.write_text(json.dumps(wrong))
        try:
            validate(mutant, expected)
        except ValueError:
            pass
        else:
            raise RuntimeError("corrupted answer escaped validation")
    for t, counts in buckets.items():
        witnesses = [mark for mark, n in enumerate(counts) if n == max(counts)]
        print(f"tick {t}: peak {max(counts)}, attained by observed marks {witnesses}")
    print("Independent reconstruction passed. Corrupted answer rejected.")


if __name__ == "__main__":
    main()
