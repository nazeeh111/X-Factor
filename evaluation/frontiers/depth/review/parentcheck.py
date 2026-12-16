"""Measure the supplied validator's reliance on the caller for the predecessor."""
from hashlib import sha256
import json
from pathlib import Path
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory
import time


def cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time()+usage.ru_utime+usage.ru_stime


def run(depth):
    start, first = time.monotonic(), cpu()
    raw = (depth / "verify.cpp").read_bytes()
    if sha256(raw).hexdigest() != "ea400d74e1bf7f61ab99cec290fec5260ae6c6bd761c93fc77989bbc88aad018":
        raise ValueError("Unreviewed version of verify.cpp")
    source = Path(__file__).resolve().with_name("parentcheck.cpp")
    with TemporaryDirectory(ignore_cleanup_errors=True) as work:
        executable = Path(work) / "test"
        (Path(work) / "audited_checker.inc").write_bytes(raw.split(b"int main(", 1)[0])
        subprocess.run(["c++", "-std=c++17", "-O0", "-Wall", "-Wextra", "-pedantic",
                        "-iquote", work, source, "-o", executable], check=True, cwd=work,
                       stdin=subprocess.DEVNULL)
        result = subprocess.run([executable], cwd=work, capture_output=True, text=True,
                                stdin=subprocess.DEVNULL, check=True)
        if result.stderr or result.stdout.strip() != "miswired=accepted correct=unpaid":
            raise ValueError("Unexpected validator behavior")
        print(json.dumps(dict(phase="parentcheck", result=result.stdout.strip(),
                              cpu=round(cpu()-first, 6), elapsed=round(time.monotonic()-start, 6)),
                         sort_keys=True), flush=True)
    if Path(work).exists() and any(Path(work).iterdir()):
        raise ValueError("Unchecked temporary files")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise ValueError("Expected the depth directory")
    run(Path(sys.argv[1]).resolve())
