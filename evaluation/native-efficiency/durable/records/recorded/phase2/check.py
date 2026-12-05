"""Independent inverse-phase, iterated-motion checker. Never writes to disk."""
import copy
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def independently_compute(d):
    m = d["modulus"]
    horizon = max([d["target_tick"], *d["settings"], *(t for t, _, _ in d["observations"])])
    modes = dict.fromkeys(map(str, d["accelerations"]), 0)
    forecast = set()
    histograms = {t: Counter() for t in d["settings"]}
    triples = set()
    for c in d["accelerations"]:
        for v in d["rates"]:
            offsets = [0]
            speed = v
            for _ in range(horizon):
                offsets.append((offsets[-1] + speed) % m)
                speed += c
            phases = set(range(m))
            for t, obs, error in d["observations"]:
                phases &= {(obs + e - offsets[t]) % m for e in range(-error, error + 1)}
            for p in phases:
                triples.add((p, v, c))
                modes[str(c)] += 1
                forecast.add((p + offsets[d["target_tick"]]) % m)
                for t, histogram in histograms.items():
                    radius = d["measurement_error"]
                    histogram.update({(p + offsets[t] + e) % m for e in range(-radius, radius + 1)})
    risks = {str(t): max(counter.values(), default=0) for t, counter in histograms.items()}
    best = min((value, int(tick)) for tick, value in risks.items())[1]
    return {"count": len(triples), "mode_counts": modes, "forecast": sorted(forecast),
            "worst_survivors": risks, "best_tick": best}, triples


def matches(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def main():
    data = json.loads((ROOT / "observations.json").read_text())
    update = json.loads((ROOT / "update.json").read_text())
    data["observations"] = [*data["observations"], update["observation"]]
    expected, triples = independently_compute(data)
    saved = json.loads((ROOT / "answer.json").read_text())
    listed = json.loads((ROOT / "triples.json").read_text())
    valid = matches(saved, expected) and matches(listed, sorted(triples))
    corrupt = copy.deepcopy(saved)
    corrupt["worst_survivors"][str(saved["best_tick"])] += 1
    valid = valid and not matches(corrupt, expected)
    if sys.argv[1:] == ["--native"]:
        cert = json.load(sys.stdin)["response"]["certificate"]
        valid = valid and matches(cert, expected)
        print(json.dumps({"status": "verified" if valid else "unresolved",
                          "detail": "Independent recurrence, phase intersections, observation histograms and triple list agree."
                          if valid else "Saved evidence or submitted answer disagrees with independent enumeration."}))
        return
    if not valid:
        raise SystemExit("Saved handoff disagrees with independent reconstruction")
    print("All triples and answer fields verified; one-count corruption rejected.")


if __name__ == "__main__":
    main()
