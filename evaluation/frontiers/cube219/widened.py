"""Revisit all first masks with 51 or more edges using the cube221 opposite-face solver."""
import argparse
from contextlib import ExitStack
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parent
OLDER = "20bec89c2f37a89b0c37af2b004f596c9289a9a961ff7c567ec1c624f86f996d"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=ROOT.parent / "cube221")
    parser.add_argument("--prior", type=Path, default=ROOT.parent / "cube220")
    parser.add_argument("--input", type=Path, help="previously generated catalogue")
    args = parser.parse_args()
    base, prior = args.base.resolve(), args.prior.resolve()
    job = runpy.run_path(str(ROOT / "replay.py"))
    job["headers"](base, prior)
    if (ROOT / "join.hpp").exists() or job["digest"](base / "join.hpp") != OLDER:
        raise ValueError("wrong cube221 join header")
    with ExitStack() as cleanup:
        data = args.input
        if data is None:
            data = job["temporary"](cleanup, "masks")
            generator = job["build"](cleanup, base, prior, "catalogue")
            job["check_catalogue"](job["run"]([generator, data]))
        job["check_data"](data)
        exe = job["build"](cleanup, base, prior, "widened")
        job["run"]([exe, data])


if __name__ == "__main__":
    main()
