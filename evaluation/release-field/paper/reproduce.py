"""Recompute the manuscript table, control, and input to the figure."""
from collections import Counter
import argparse
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE if (HERE / "release-field").is_dir() else HERE.parent.parent
sys.path.insert(0, str(ROOT / "release-field"))
import reference


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extended", action="store_true", help="Replay the post-trial branch certificates (C++17)")
    args = parser.parse_args()
    data = ROOT / "field-research" / "ta32"
    schedule = subprocess.check_output([sys.executable, data / "verify.py", "--witness", data / "witness.json"])
    checked = json.loads(schedule)
    assert (checked["lower"], checked["upper"]) == (1774, 1783)
    records = reference.analyze()
    expected = {"2": {"retained": 99, "capacity": 6},
                "3": {"retained": 380, "capacity": 69, "cycle": 4, "path": 2}}
    for size in (2, 3):
        rows = records[str(size)]
        counts = Counter(verdict for _, verdict in rows.values())
        assert counts == expected[str(size)]
        for free in combinations(range(15), size):
            assert reference.propagate(free, reference.arcs_for(free), 1783) == "unknown"
        print(f"{size} released machines: {dict(counts)}; feasible-horizon exclusions: 0.")
    bins = Counter(floor for floor, _ in records["3"].values() if floor <= 1782)
    assert bins == {1778: 1, 1779: 16, 1780: 2, 1781: 13, 1782: 43}
    print(f"Figure 1: {sorted(bins.items())}")
    release, tail = reference.bounds(reference.arcs_for({10, 11}))
    operations = [15 * job + step for job, step in ((24, 13), (21, 13), (25, 11))]
    assert all(i in reference.CHAINS[11] for i in operations)
    assert [(release[i], reference.DUR[i], 1782 - tail[i]) for i in operations] == [
        (1461, 71, 1600), (1507, 19, 1555), (1533, 73, 1623)]
    print("Worked exclusion: 163 units of required work in 162 available units.")
    if args.extended:
        subprocess.run([sys.executable, "-B", "-S", ROOT / "release-field" / "extension" / "replay.py",
                        "--data", data], check=True)


if __name__ == "__main__":
    main()
