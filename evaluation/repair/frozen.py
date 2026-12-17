"""Materialize the exact pre-review experiment from the project's own Git history."""
from argparse import ArgumentParser
import hashlib
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VERSION = "80474041bd7d437ff99aa185ea5e69d2da9d52dd"
RUNTIME = "10516f06fd1b704588fdc0c3e6f879adfa8bf84491153488b779c098151b33ae"
REVIEW = "b85268c9a80844372d02361e0e7a6751775c42702bdfa57b0aedadf97b5b1279"


def require(ok, what):
    if not ok:
        raise ValueError(what)


def files(path, expected):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected, "Changed file list")
    return {name:key for key,name in (line.split("  ") for line in raw.decode().splitlines())}


def stage(root):
    bench = root/"bench"
    dest = root/"assessment"/"output"
    current = files(HERE/"runtime.sha256",RUNTIME)
    checks = files(HERE/"assessment"/"SHA256SUMS",REVIEW)
    bench.mkdir(parents=True)
    dest.mkdir(parents=True)
    command = ["git","-C",str(ROOT),"archive",VERSION,"--",*sorted(current)]
    with subprocess.Popen(command,stdout=subprocess.PIPE) as source:
        with tarfile.open(fileobj=source.stdout,mode="r|") as archive:
            for item in archive:
                if item.isdir():
                    continue
                require(item.isreg() and item.name in current, "Unexpected member")
                path = bench/item.name
                data = archive.extractfile(item).read()
                require(hashlib.sha256(data).hexdigest()==current.pop(item.name), "Changed input "+item.name)
                path.parent.mkdir(exist_ok=True,parents=True)
                path.write_bytes(data)
        require(source.wait()==0 and not current, "Missing recorded inputs")
    for name,digest in checks.items():
        raw = (HERE/"assessment"/name).read_bytes()
        require(hashlib.sha256(raw).hexdigest()==digest, "Changed independent review")
        (dest/name).write_bytes(raw)
    return dest/"checks.py"


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--keep", type=Path, help="Materialize in a new folder")
    args = parser.parse_args()
    if args.keep:
        args.keep.mkdir()
        program = stage(args.keep.resolve())
        subprocess.run([sys.executable,"-IBS",program],check=True)
    else:
        with TemporaryDirectory() as folder:
            program = stage(Path(folder).resolve())
            subprocess.run([sys.executable,"-IBS",program],check=True)
