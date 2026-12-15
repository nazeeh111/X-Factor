"""Recreate the independent reader's public packet before opening either key."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
VIEW = HERE.parent / "application/view.py"


def render(source, target):
    if sha256(VIEW.read_bytes()).hexdigest() != "b0217b3c648319ebddbb3f520cd79a68013629b3a926c3a893c507bb5c4f318d":
        raise ValueError("Different evidence renderer")
    with TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path / "view.py").write_bytes(VIEW.read_bytes())
        (path / "commitment.sha256").write_bytes((HERE / "commitment.sha256").read_bytes())
        subprocess.run([sys.executable, "-IBS", path / "view.py", source, target], check=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("target", type=Path)
    args = p.parse_args()
    render(args.source, args.target)
