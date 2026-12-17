"""Materialize the exact Lake inputs without downloading unrelated repository history."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time

HERE = Path(__file__).resolve().parent


def packages():
    manifest = (HERE / "lake-manifest.json").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != "7cc573f69b1c670850a989fee7d4fa836fcabcc155991e34b4fd151e4a188fcc":
        raise ValueError("Changed dependency list")
    for item in json.loads(manifest)["packages"]:
        path = HERE / ".lake/packages" / item["name"]
        rev = item["rev"]
        if not re.fullmatch("[a-f0-9]{40}", rev):
            raise ValueError("Expected a pinned git revision")
        print(item["name"], rev, flush=True)
        # This helper is for a clean checkout. Never replace existing work.
        path.mkdir(parents=True)
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=path, text=True, timeout=360).strip()
        git("init", "-q")
        git("remote", "add", "origin", item["url"])
        for attempt in range(3):
            try:
                git("fetch", "--quiet", "--no-tags", "--depth=1", "origin", rev)
                break
            except subprocess.CalledProcessError:
                if attempt == 2:
                    raise
                time.sleep(2**attempt)
        git("checkout", "-q", "--detach", rev)
        if git("rev-parse", "HEAD") != rev or git("status", "--porcelain"):
            raise ValueError("Dependency does not match its pinned revision")


if __name__ == "__main__":
    packages()
