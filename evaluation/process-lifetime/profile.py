"""Measure launch cost on a healthy local calculator with and without supervision."""
import json
from pathlib import Path
import platform
from statistics import median
import subprocess
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from integrations import adapter_io

INPUT = b"41"
CALCULATE = [sys.executable, "-I", "-S", "-c", "import sys; print(int(sys.stdin.buffer.read()) + 1)"]


def exchange(kind, argv):
    if kind == "direct":
        return subprocess.run(argv, input=INPUT, stdout=subprocess.PIPE, timeout=4, check=True).stdout
    completed, output, size = adapter_io.exchange(argv, INPUT, cwd=ROOT, env=None, timeout=4, limit=16)
    completed.check_returncode()
    assert size == len(output)
    return output


def main():
    if len(sys.argv) == 2:
        sys.stdin.buffer.read()
        sys.stdout.buffer.write(exchange(sys.argv[1], CALCULATE))
        return
    costs = {}
    for depth in ("flat", "nested"):
        pairs = []
        for i in range(12):
            pair = {}
            for kind in (("direct", "supervised") if i % 2 == 0 else ("supervised", "direct")):
                argv = CALCULATE if depth == "flat" else [sys.executable, "-B", "-S", __file__, kind]
                start = perf_counter()
                assert int(exchange(kind, argv)) == 42
                pair[kind] = round((perf_counter() - start) * 1000, 3)
            pairs.append(pair)
        costs[depth] = {
            "milliseconds": pairs,
            "median_ms": {kind: median(pair[kind] for pair in pairs) for kind in ("direct", "supervised")},
        }
    print(json.dumps({"python": platform.python_version(), "system": platform.system(),
                      "architecture": platform.machine(), "observations": costs}, indent=2))


if __name__ == "__main__":
    main()
