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
    if raw.encode("ascii") != (HERE / "splits" / "input.txt").read_bytes():
        raise ValueError("Split certificate and movement premises concern different inputs")
    flags = ["-fsanitize=undefined", "-fno-sanitize-recover=undefined"] if args.sanitize else []
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "ta32"
        start = time.monotonic()
        subprocess.run(["c++", "-std=c++17", "-O3", *flags, HERE/"check.cpp", "-o", exe], check=True)
        subprocess.run([exe], input=raw, text=True, check=True)
        review = HERE / "review"
        subprocess.run(["c++", "-std=c++17", "-O3", *flags, review/"checker.cpp", "-o", exe], check=True)
        for args, log in ((["1782", "27", "control"], "control.txt"), (["1782"], "run.txt")):
            out = subprocess.run([exe, *args], input=raw, text=True, check=True, capture_output=True)
            expected = (review/log).read_text()
            if log == "control.txt":
                expected = "7258 orders on each machine\n" + expected
            if out.stderr + out.stdout != expected:
                raise ValueError(f"Independent result differs from {log}: {out.stderr} {out.stdout}")
            if log == "run.txt" and "H=1782 cap=27 EXCLUDED" not in out.stdout:
                raise ValueError("An assignment survived")
            print(out.stdout, end="")
        cpu = resource.getrusage(resource.RUSAGE_CHILDREN)
        print(f"Build and replay {time.monotonic()-start:.3f} wall s, {cpu.ru_utime+cpu.ru_stime:.3f} child CPU s")


if __name__ == "__main__":
    main()
