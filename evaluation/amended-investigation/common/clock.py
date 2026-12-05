"""Local wall clock and append-only-by-convention submission receipts."""
import hashlib
import json
from pathlib import Path
import sys
import time


def main():
    action, *artifacts = sys.argv[1:]
    start = Path(".clock.json")
    if action == "start":
        with start.open("x") as out:
            json.dump({"monotonic_ns":time.monotonic_ns(),"utc_epoch":time.time(),"limit":240}, out)
    settings = json.loads(start.read_text())
    elapsed = (time.monotonic_ns() - settings["monotonic_ns"]) / 1e9
    if action in ("start", "time"):
        print(f"{max(0, settings['limit'] - elapsed):.2f} seconds remaining")
        return
    if action != "seal":
        raise SystemExit("Expected start, time or seal")
    docs = ["answer.json"] + (["report.md"] if Path("report.md").exists() else []) + artifacts
    if len(set(docs)) != len(docs) or any(Path(p).name != p for p in docs):
        raise SystemExit("Use unique bare filenames")
    files = {name:Path(name).read_bytes() for name in docs}
    json.loads(files["answer.json"])
    elapsed = (time.monotonic_ns() - settings["monotonic_ns"]) / 1e9
    if elapsed > settings["limit"]:
        raise SystemExit("Deadline passed, no seal")
    entry = Path("receipts") / str(time.monotonic_ns())
    entry.mkdir(parents=True)
    for name,data in files.items():
        (entry / name).write_bytes(data)
    receipt = {"elapsed":round(elapsed,6), "sha256":{n:hashlib.sha256(b).hexdigest() for n,b in files.items()}}
    (entry / "receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
