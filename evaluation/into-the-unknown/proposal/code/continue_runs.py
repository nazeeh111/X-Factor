"""Follow the predeclared iteration checkpoints and preserve all attempted extensions."""
import argparse
from pathlib import Path

from experiment import series, perform, DEFAULT


def extensions(which, length):
    if which == "gray":
        for spec in series("gray"):
            yield dict(spec, name=spec["name"]+f"-{length}", length=length)
    elif which == "photos":
        # After observing the stationary example crop, use the identical MIR
        # locations as the grayscale comparison, retaining the RGB channels.
        for spec in series("split"):
            yield dict(spec, name=spec["name"]+f"-mir-{length}", source="mir", length=length)
    elif which in {"color", "color-mir"}:
        for spec in series("color"):
            source = "mir" if which == "color-mir" else "examples"
            yield dict(spec, name=spec["name"]+f"-{source}-{length}", source=source, length=length)
    elif which == "extensions":
        yield dict(name=f"joint-{length}", layout="joint", methods=[("pgm", {}, None),
                   ("capped", {}, None)], length=length, k=4, source="mir")
        yield dict(name=f"separate-{length}", layout="vector", methods=[("per-channel", {}, None),
                   ("pgm", {}, "pgm")], length=length, k=4, source="mir")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("which", choices=("gray", "photos", "color", "color-mir", "extensions"))
    cli.add_argument("length", type=int)
    cli.add_argument("--output", type=Path, default=DEFAULT)
    args = cli.parse_args()
    for case in extensions(args.which, args.length):
        perform(**case, destination=args.output)
