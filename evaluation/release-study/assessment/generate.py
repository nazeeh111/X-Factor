"""Deterministically generate two finite research inputs. Run only to create data."""
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON = HERE.parent / "common"


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def main():
    rng = random.Random(127102)
    groups = []
    for group in range(8):
        options = []
        for option in range(6):
            common = set(rng.sample(range(48), rng.randrange(3, 7)))
            option_masks = []
            for condition in range(3):
                coverage = (common - set(rng.sample(sorted(common), 1))) | set(rng.sample(range(48), 3))
                option_masks.append(sorted(coverage))
            options.append(option_masks)
        groups.append(options)
    save(COMMON / "array.json", {"condition_weights": [[rng.randint(1, 10) for _ in range(48)]
            for _ in range(3)], "groups": groups})
    baseline = {"total": 23, "quantities": ["a", "b", "c", "d", "e", "f", "g"],
        "readings": [
            {"coefficients": [1,0,2,1,3,1,0], "interval": [27,31]},
            {"coefficients": [0,2,0,1,2,0,3], "interval": [23,27]},
            {"coefficients": [3,1,0,1,0,2,1], "interval": [21,25]},
            {"coefficients": [0,1,1,0,1,0,0], "interval": [11,13]},
            {"coefficients": [1,0,1,1,0,0,1], "interval": [10,12]}],
            "response": [-2,4,3,-1,2,0,5]}
    save(COMMON / "prior-data.json", baseline)
    save(COMMON / "service-bulletin.json", {"reading_index_zero_based": 2, "replacement_interval": [26,30]})

if __name__ == "__main__":
    main()
