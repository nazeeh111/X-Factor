"""One local request and reply at a time. Only the separate observer supplies evidence."""
import fcntl
from hashlib import sha256
import json
from pathlib import Path
import sys
import time


def main():
    home = Path(__file__).resolve().parent
    args = sys.argv[1:]
    body = sys.stdin.buffer.read(8193) if args in (["calc"], ["finish"]) else b""
    try:
        size = sum(len(word.encode())+1 for word in args) + len(body)
        if not args or size > 8192:
            raise ValueError("Command size")
        data = body.decode()
    except (UnicodeError, ValueError):
        args = ["refused", "finish" if args == ["finish"] else "input"]
        data = ""
    request = json.dumps([args, data], ensure_ascii=False, separators=(",", ":")).encode()
    with (home / "client.lock").open("ab") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        index = len(list(home.glob("*.sent")))
        stem = home / f"{index:04d}"
        start = time.monotonic()
        if (home / "closed").exists():
            raise SystemExit("Session closed.")
        with stem.with_suffix(".request").open("xb") as f:
            f.write(request)
        stem.with_suffix(".sent").write_text(sha256(request).hexdigest())
        ready = stem.with_suffix(".ready")
        while not ready.is_file() or ready.stat().st_size != 64:
            if (home / "closed").exists() or time.monotonic()-start > 365:
                raise SystemExit("Session closed or observer absent.")
            time.sleep(0.04)
        raw = stem.with_suffix(".reply").read_bytes()
        if sha256(raw).hexdigest() != ready.read_text():
            raise SystemExit("Changed delivery")
        success = False
        try:
            count = sys.stdout.buffer.write(raw)
            sys.stdout.buffer.flush()
            success = count == len(raw)
        finally:
            tag = "ok " if success else "no "
            with stem.with_suffix(".ack").open("x") as f:
                f.write(tag + sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
