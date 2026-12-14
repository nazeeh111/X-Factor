"""Price the visible record lines using a locally available o200k_base encoding."""
from argparse import ArgumentParser
import importlib.metadata
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from supply import price, read, require, write


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    import tiktoken
    print("tiktoken", importlib.metadata.version("tiktoken"))
    encoder = tiktoken.get_encoding("o200k_base")
    blocks = read(args.folder / "public.json")
    counts = price(blocks, encoder)
    target = args.folder / "prices.json"
    if args.check:
        require(read(target) == counts, "Altered evidence prices")
    else:
        write(target, counts)
    for idx, costs in enumerate(counts):
        print(idx, len(costs), sum(n for n,_ in costs.values()))


if __name__ == "__main__":
    main()
