"""Reproduce the direct Ta32 inversion search, including the first unresolved profile."""
import argparse
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scheduling"))
import replay as source

# Visited nodes, rejected leaves, machine evaluations, cache hits, order splits.
EXPECTED = {
    26: (247, 124, 23829, 2116, 0),
    27: (1817, 909, 175267, 32402, 0),
    28: (7275, 3638, 612385, 109469, 0),
    29: (19623, 9812, 1896948, 401473, 0),
    30: (60013, 30007, 5601659, 1130586, 0),
    31: (167111, 83556, 16270219, 3357300, 0),
    32: (471909, 235955, 44402076, 8437042, 16),
    33: (1193941, 596971, 110851716, 20239671, 426),
}
STOP = (119168, 59572, 11167870, 2272663, 0)
PROFILE = "unresolved 3 3 1 3 2 1 4 2 2 3 1 4 1 0 2\n"


def inspect(result, budget, stop):
    expected = STOP if stop else EXPECTED[budget]
    nodes, leaves, calls, hits, splits = expected
    prefix = PROFILE if stop else ""
    prefix += (f"pair splits={splits}\n"
               f"budget={budget} closed={int(not stop)} nodes={nodes} leaves={leaves} "
               f"lookups={calls} hits={hits} cpu=")
    if result.returncode != int(stop) or not re.fullmatch(
            re.escape(prefix) + r"[0-9]+(?:\.[0-9]+)?\n", result.stdout):
        raise ValueError(f"Unexpected search result ({result.returncode})\n"
                         + result.stdout + result.stderr)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("budget", type=int, choices=sorted(EXPECTED))
    cli.add_argument("--stop-at-profile", action="store_true",
                     help="reproduce the cost-only failure at 32")
    cli.add_argument("--cpu", type=int, default=3000, help="process seconds for the search")
    args = cli.parse_args()
    stop = args.stop_at_profile
    if (stop and args.budget != 32) or not 1 <= args.cpu <= 999999:
        cli.error("Use budget 32 to replay the failure. The CPU limit is 1 to 999999.")
    raw = source.validate(source.data())
    if raw.encode("ascii") != (HERE.parent / "splits" / "input.txt").read_bytes():
        raise ValueError("The split search uses a different instance or witness")
    start = time.monotonic()
    with tempfile.TemporaryDirectory() as folder:
        program = Path(folder) / "direct"
        subprocess.run(["c++", "-std=c++17", "-O3", "-Wall", "-Wextra",
                        HERE / "first.cpp", "-o", program], check=True)
        for arguments, payload in ((("26", "4", "wrong"), raw), (("33", "12", "pairs"), raw+"0"),
                                   (("26junk", "12", "pairs"), raw), (("27", "4", "pairs"), "")):
            trial = subprocess.run([program, *arguments], input=payload, text=True)
            if trial.returncode != 2:
                raise ValueError("Bad input was accepted")
        result = subprocess.run([program, str(args.budget), str(args.cpu),
                                 "profiles" if stop else "pairs"], input=raw,
                                text=True, capture_output=True)
        inspect(result, args.budget, stop)
        print(result.stdout, end="")
        print(f"Build, controls and search {time.monotonic()-start:.3f} elapsed seconds")
        if stop:
            print("Reproduced the unresolved profile. No exclusion follows from this run.")


if __name__ == "__main__":
    main()
