"""Measure retained adapter stdout, temporary-file volume, and one-round latency."""
import argparse
import json
from pathlib import Path
import statistics
import sys
import tempfile
import time
from unittest.mock import patch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    sys.path.insert(0, str(args.engine.resolve()))
    import xfactor

    original = tempfile.TemporaryFile
    sizes = []

    class TrackedFile:
        def __enter__(self):
            self.file = original()
            return self.file

        def __exit__(self, *exception):
            sizes.append(self.file.seek(0, 2))
            self.file.close()

    normal = ("import json,sys; p=json.load(sys.stdin); "
              "print(json.dumps(dict(request_id=p['request_id'], strategy='count', claim='two')))")
    large = "import sys; sys.stdin.buffer.read(); sys.stdout.buffer.write(b'x' * (16 * 1024**2))"
    request = dict(request_id="control", instructions="")
    for label, program in (("valid", normal), ("oversized", large)):
        times = []
        state = dict(config={"model": [sys.executable, "-c", program]}, cwd=str(args.engine))
        for _ in range(7):
            sizes.clear()
            start = time.perf_counter()
            with patch.object(tempfile, "TemporaryFile", TrackedFile):
                try:
                    result = xfactor.invoke(state, "model", request)
                except xfactor.RejectedModelOutput as rejection:
                    assert label == "oversized" and rejection.size == 16 * 1024**2
                    assert len(rejection.data) == xfactor.LIMIT
                else:
                    assert label == "valid" and result["claim"] == "two"
            times.append(round((time.perf_counter() - start) * 1000, 2))
        print(json.dumps(dict(case=label, trials_ms=times, median_ms=statistics.median(times),
                              temporary_file_bytes=sum(sizes))))


if __name__ == "__main__":
    main()
