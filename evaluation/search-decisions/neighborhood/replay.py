"""Replay the local census around the published Toeplitz sign witness."""
import argparse
import csv
import hashlib
import json
from math import comb, isqrt
import os
from pathlib import Path
import runpy
import shlex
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def signed_determinant(center, offsets, determinant):
    signs = center.copy()
    for offset in offsets:
        signs[22 + offset] *= -1
    return determinant([[signs[22 + col - row] for col in range(23)] for row in range(23)])


def check_receipts(results, center, determinant):
    receipts = HERE / "receipts"
    for name, expected in results["receipt_sha256"].items():
        require(hashlib.sha256((receipts / name).read_bytes()).hexdigest() == expected, name)
    for name in ("native-through-four.json", "native-five-through-seven.json"):
        require(json.loads((receipts / name).read_bytes())["status"] == "verified", name)

    def rows(name):
        with (receipts / name).open(newline="") as stream:
            return list(csv.DictReader(stream, delimiter="\t"))

    fifth, sixth, prefix = rows("modular-prefix.tsv")
    suffix, = rows("modular-suffix.tsv")
    boundary = int(prefix["count"])
    require(prefix["status"] == "incomplete" and int(suffix["first_rank"]) == boundary,
            "distance-seven intervals must meet")
    last = int(suffix["end_rank_exclusive"])
    require(last == comb(45, 7) and int(suffix["count"]) == last - boundary
            and suffix["status"] == "complete", "distance-seven suffix coverage")
    for k, parts in [(5, [fifth]), (6, [sixth]), (7, [prefix, suffix])]:
        saved = results["shells"][k]
        require(all(int(p["distance"]) == k for p in parts), "receipt shell")
        require(sum(int(p["count"]) for p in parts) == saved["count"], "receipt populations")
        require(max(int(p["max_abs_det"]) for p in parts) == saved["maximum"], "receipt maxima")
        for field, key in [("ties_with_base", "equal_to_center"),
                           ("strict_improvements", "greater_than_center")]:
            require(sum(int(p[field]) for p in parts) == saved[key], field)
        for part in parts:
            for winner in part["maximizing_mask:signed_det"].split(","):
                mask, score = map(int, winner.split(":"))
                indices = [j for j in range(45) if (mask >> j) & 1]
                require(len(indices) == k and mask < 2**45, "receipt winner mask")
                offsets = [j - 22 for j in indices]
                require(signed_determinant(center, offsets, determinant) == score and
                        abs(score) == int(part["max_abs_det"]), "receipt winner score")
                if k == 7:
                    rank = last - 1 - sum(comb(44 - j, 7 - i) for i, j in enumerate(indices))
                    lo, hi = (0, boundary) if part is prefix else (boundary, last)
                    require(lo <= rank < hi, "distance-seven winner rank")


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="enumerate all eight shells (default 0–4)")
    parser.add_argument("--kernel", choices=("both", "bareiss", "modular"), default="both",
                        help="choose which exact computation to replay")
    args = parser.parse_args()
    # Confirm the bounds used in both implementations and the modular field.
    prime = 4294967291
    require(all(prime % n for n in range(2, isqrt(prime) + 1)), "modulus is composite")
    bound = isqrt(23**23) // 2**22
    require(bound == 1089457290 and 2 * bound < prime, "centered residue bound")
    require(all((k + 1)**(k + 1) < 2**(62 + 2*k) for k in range(23)), "minor bound")

    results = json.loads((HERE / "results.json").read_bytes())
    raw = (PARENT / "certificates/b-candidate.json").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == results["center_sha256"], "center digest")
    center = json.loads(raw)["certificate"]["diagonals"]
    require(len(center) == 45 and all(type(x) is int and abs(x) == 1 for x in center), "center signs")
    determinant = runpy.run_path(str(PARENT / "scientific-inputs/case-b/checker.py"))["determinant"]
    saved = results["shells"]
    require([row["distance"] for row in saved] == list(range(8)), "eight shells required")
    expected = []
    for k, row in enumerate(saved):
        offsets = row["flipped_offsets"]
        require(len(offsets) == k and len(set(offsets)) == k and
                all(type(j) is int and -22 <= j <= 22 for j in offsets), "invalid winning offsets")
        require(row["count"] == comb(45, k), "wrong shell population")
        require(abs(signed_determinant(center, offsets, determinant)) == row["maximum"],
                f"winner at distance {k} differs")
        mask = sum(1 << (offset + 22) for offset in offsets)
        expected.append([k, row["count"], row["maximum"], row["maximizers"],
                         row["greater_than_center"], row["equal_to_center"], mask])
    check_receipts(results, center, determinant)
    print("Checked all eight shell winners and the two independent distance-seven intervals.", flush=True)

    radius = 7 if args.full else 4
    kernels = ("bareiss", "modular") if args.kernel == "both" else (args.kernel,)
    compiler = shlex.split(os.environ.get("CXX", "c++"))
    with tempfile.TemporaryDirectory() as build:
        for kernel in kernels:
            binary = Path(build) / kernel
            subprocess.run([*compiler, "-std=c++17", "-O3", str(HERE / f"{kernel}.cpp"),
                            "-o", str(binary)], check=True)
            print(f"Enumerating distances 0–{radius} with {kernel} ...", flush=True)
            result = subprocess.run([str(binary), str(radius)], input=" ".join(map(str, center)) + "\n",
                                    text=True, capture_output=True, check=True)
            measured = [list(map(int, line.split())) for line in result.stdout.splitlines()]
            require(measured == expected[:radius + 1], f"{kernel} census differs")
            count = sum(row[1] for row in measured)
            print(f"{kernel} agrees on {count:,} assignments.", flush=True)


if __name__ == "__main__":
    run()
