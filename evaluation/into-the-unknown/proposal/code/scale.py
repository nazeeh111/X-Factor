"""Larger color anchors. Keep the whole-patch and many-patch stress tests distinct."""
import argparse
from pathlib import Path

from experiment import perform, DEFAULT

# The full setting needs substantially more RAM and CPU. It is explicit opt-in.
SIZES = {"many":(40,32), "wide":(4,64), "single":(1,256), "full":(40,256)}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("tier",choices=SIZES)
    cli.add_argument("--steps",type=int,default=100)
    cli.add_argument("--only",choices=("scalar","vector"))
    cli.add_argument("--output",type=Path,default=DEFAULT)
    args = cli.parse_args()
    k,n = SIZES[args.tier]
    for layout in [args.only] if args.only else ("vector","scalar"):
        name = f"size-{args.tier}-{layout}-{args.steps}"
        perform(name=name,layout=layout,methods=[("pgm",{},"pgm")],k=k,n=n,m=64,seed=345,
                source="mir",length=args.steps,destination=args.output)
