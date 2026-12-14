"""Compile and replay one saved split tree. No nonstandard dependencies."""
from argparse import ArgumentParser
from pathlib import Path
from subprocess import run
from tempfile import NamedTemporaryFile
from contextlib import ExitStack
import sys


def command(*args, expect=0, message=None):
    result = run(list(map(str, args)), capture_output=True, text=True)
    if result.returncode != expect or (message is not None and message not in result.stderr):
        raise RuntimeError(f"Failed {args[0]} with status {result.returncode}\n"
                           + result.stdout + result.stderr)
    if expect == 0:
        print(result.stdout, end="", flush=True)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
    return result.stdout


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("budget", nargs="?", type=int, default=34)
    parser.add_argument("--regenerate", action="store_true",
                        help="Also regenerate the tree and compare every byte")
    parser.add_argument("--cxx", default="c++")
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    tree = here / f"{args.budget}.tree"
    if not tree.is_file():
        parser.error("No saved tree for this budget")
    data = here / "input.txt"
    command(sys.executable, here / "orders.py", data)
    with ExitStack() as stack:
        def scratch():
            with NamedTemporaryFile(dir=here, prefix=".replay-", delete=False) as f:
                path = Path(f.name)
            stack.callback(path.unlink, missing_ok=True)
            return path

        def build(name):
            binary = scratch()
            command(args.cxx, "-std=c++17", "-O3", "-Wall", "-Wextra",
                    here / f"{name}.cpp", "-o", binary)
            return binary

        command(build("tests"), data)
        check = build("check")
        invalid = scratch()
        invalid.write_text(".\n")
        command(check, data, 31, invalid, expect=1, message="Unsupported leaf")
        invalid.write_text("!\n")
        command(check, data, 31, invalid, expect=1, message="Invalid or unresolved branch")
        invalid.write_text("@450,7,..\n")
        command(check, data, 31, invalid, expect=1, message="Bad time split")
        print("Rejected unsupported, unresolved and malformed trees.", flush=True)
        command(check, data, args.budget, tree)
        if args.regenerate:
            saved = scratch()
            command(build("bound"), data, args.budget, saved)
            if saved.read_bytes() != tree.read_bytes():
                raise ValueError("Tree bytes differ")
            print("Regenerated tree matched byte for byte.")


if __name__ == "__main__":
    main()
