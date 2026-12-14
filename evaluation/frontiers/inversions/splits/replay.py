"""Compile and replay one saved split tree. No nonstandard dependencies."""
from argparse import ArgumentParser
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import gzip
from hashlib import sha256
import shutil
import sys


def command(*args, expect=0, message=None, cwd=None):
    result = run(list(map(str, args)), capture_output=True, text=True, cwd=cwd)
    if result.returncode != expect or (message is not None and message not in result.stderr):
        raise RuntimeError(f"Failed {args[0]} with status {result.returncode}\n"
                           + result.stdout + result.stderr)
    if expect == 0:
        print(result.stdout, end="", flush=True)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
    return result.stdout


def extension(here, work):
    # Materialize the two experimentally tested sources byte for byte.
    path = here / "extension"
    for name in ("bound.cpp", "check.cpp", "tests.cpp"):
        shutil.copyfile(here / name, work / name)
    command(sys.executable, "-IBS", path / "variants.py", cwd=work)
    for key, expected in [
        ("bound", "d62766f268d34e139eb9b16e5ec1a0bf89da2bc37293cd63f0aeb2dd9889a15e"),
        ("check", "1d3c53fd9078b72fa6a030c05466c0f9b95611ac0befc7bed7e51b97c0e5f2c1"),
    ]:
        name = f"{key}.cpp"
        code = (work / ("trial-" + name)).read_bytes()
        if sha256(code).hexdigest() != expected:
            raise ValueError("Source mismatch for " + key)
        (work / name).write_bytes(code)
    with gzip.open(path / "36.tree.gz") as stream:
        data = stream.read(5499058)
    if sha256(data).hexdigest() != "54208e6ba99c1cf0a245268e910da5e06488d7715a937867421f14c94c288a79":
        raise ValueError("Wrong budget-36 certificate")
    tree = work / "36.tree"
    tree.write_bytes(data)
    return tree


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("budget", nargs="?", type=int, default=36)
    parser.add_argument("--regenerate", action="store_true",
                        help="Also regenerate the tree and compare every byte")
    parser.add_argument("--cxx", default="c++")
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    tree = here / f"{args.budget}.tree"
    if args.budget != 36 and not tree.is_file():
        parser.error("No saved tree for this budget")
    data = here / "input.txt"
    command(sys.executable, here / "orders.py", data)
    with TemporaryDirectory() as folder:
        work = Path(folder).resolve()
        sources = here
        if args.budget == 36:
            tree = extension(here, work)
            sources = work

        def build(name):
            binary = work / name
            command(args.cxx, "-std=c++17", "-O3", "-Wall", "-Wextra",
                    sources / f"{name}.cpp", "-o", binary)
            return binary

        command(build("tests"), data)
        check = build("check")
        invalid = work / "bad.tree"
        invalid.write_text(".\n")
        command(check, data, 31, invalid, expect=1, message="Unsupported leaf")
        invalid.write_text("!\n")
        command(check, data, 31, invalid, expect=1, message="Invalid or unresolved branch")
        invalid.write_text("@450,7,..\n")
        command(check, data, 31, invalid, expect=1, message="Bad time split")
        print("Rejected unsupported, unresolved and malformed trees.", flush=True)
        if args.budget == 36:
            invalid.write_text("Ao..\n")
            command(check, data, 36, invalid, expect=1, message="Bad threshold")
        command(check, data, args.budget, tree)
        if args.regenerate:
            saved = work / "regenerated.tree"
            policy = [0] if args.budget == 36 else []
            command(build("bound"), data, args.budget, saved, *policy)
            if saved.read_bytes() != tree.read_bytes():
                raise ValueError("Tree bytes differ")
            print("Regenerated tree matched byte for byte.")


if __name__ == "__main__":
    main()
