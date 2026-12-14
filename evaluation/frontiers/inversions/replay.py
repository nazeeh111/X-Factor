"""Test the two lowest possible inversion totals conditional on the Ta32 width proofs."""
import argparse
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scheduling"))
import replay as source


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--sanitize", action="store_true")
    args = cli.parse_args()
    rows = source.data()
    raw = source.validate(rows)
    flags = ["-fsanitize=undefined", "-fno-sanitize-recover=undefined"] if args.sanitize else []
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "ta32"
        start = time.monotonic()
        subprocess.run(["c++", "-std=c++17", "-O3", *flags, HERE/"check.cpp", "-o", exe], check=True)
        subprocess.run([exe], input=raw, text=True, check=True)
        cpu = resource.getrusage(resource.RUSAGE_CHILDREN)
        print(f"Build and replay {time.monotonic()-start:.3f} wall s, {cpu.ru_utime+cpu.ru_stime:.3f} child CPU s")


if __name__ == "__main__":
    main()
