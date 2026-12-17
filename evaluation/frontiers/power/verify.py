"""Replay the algebraic bounds, global reduction, face test and local sign."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def reduction(tmp, portable):
    binary = tmp / ("portable" if portable else "proof")
    flags = ["-std=c++17", "-O3", "-fno-fast-math", "-ffp-contract=off"]
    if portable:
        flags += ["-DPORTABLE_NEIGHBORS"]
    subprocess.run([os.environ.get("CXX", "c++"), *flags, str(HERE/"proof.cpp"),
                    "-o", str(binary)], check=True)
    log = subprocess.check_output([str(binary)], text=True)
    print(log, end="", flush=True)
    nodes = re.search(r"visits=(\d+) collapsed=(\d+) leaves=(\d+) depth=(\d+) rectangle=(\d+)\n\Z",
                      log)
    if not nodes:
        raise ArithmeticError("Missing proof tree")
    v, m, l, h, r = map(int, nodes.groups())
    if not (min(l, h, r) > 0 and v == 2*(l+r)-1+m):
        raise ArithmeticError("Incomplete proof tree")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--both", action="store_true",
                        help="Also use the standard nextafter implementation.")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="power-proof-") as tmp:
        reduction(Path(tmp), False)
        if args.both:
            reduction(Path(tmp), True)
    subprocess.run([sys.executable, "-B", "-S", str(HERE/"point.py")], check=True)
    print("Verified the sharp integer 208 and the decimal threshold bracket.")


if __name__ == "__main__":
    main()
