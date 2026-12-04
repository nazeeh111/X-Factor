"""Start a timed author window and seal the submitted bytes in a new directory."""
import argparse
import hashlib
import json
from pathlib import Path
import time

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("desk", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--seconds", type=int, default=300)
args = parser.parse_args()
if not args.desk.is_dir() or args.seconds <= 0 or any((args.desk / n).exists() for n in ("clock.json", "DONE", "certificate.json")):
    parser.error("use a fresh prepared desk and a positive time allowance")
args.output.mkdir(exist_ok=False)
start, utc = time.monotonic(), time.time()
clock = {"start_mono": start, "start_utc_unix": utc, "seconds": args.seconds}
(args.desk / "clock.json").write_text(json.dumps(clock))
print(json.dumps(clock), flush=True)
end = start + args.seconds
sealed = args.desk / "DONE"
while time.monotonic() < end and not sealed.exists():
    time.sleep(min(0.15, max(0, end - time.monotonic())))
elapsed = min(args.seconds, time.monotonic() - start)
if sealed.is_file():
    elapsed = min(elapsed, max(0, sealed.stat().st_mtime - utc))
files = {}
for name in ("certificate.json", "report.md", "events.jsonl"):
    path = args.desk / name
    if path.is_symlink() or not path.is_file():
        continue
    info = path.stat()
    if info.st_mtime > utc + elapsed + 0.000001 or info.st_size >= 4194304:
        continue
    data = path.read_bytes()
    (args.output / name).write_bytes(data)
    files[name] = {"sha256": hashlib.sha256(data).hexdigest(), "seconds": round(info.st_mtime - utc, 4)}
result = dict(clock, closed_seconds=elapsed, captured_at=time.time(), files=files)
(args.output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
