"""Measure read-time ordering on the exact corpus supplied to the upstream methods."""
from argparse import ArgumentParser
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exposure
from upstream import start, stop


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    with args.destination.open("x") as log:
        for label in exposure.BANKS:
            rows, docs, queries, _, _ = exposure.load(label)
            for direction in (0, 1):
                order = list(rows)
                random.Random(732249).shuffle(order)
                if direction:
                    order.reverse()
                for name in exposure.METHODS[::1 if direction == 0 else -1]:
                    answers = []
                    for q in queries:
                        before = start()
                        hits = exposure.local(q, order, rows, docs, name)
                        timing = stop(before)
                        answers.append(dict(ids=hits, **timing))
                    row = dict(label=label, direction=direction, method=name, rows=answers)
                    print(exposure.dump(row), file=log, flush=True)
                    print(label, name, direction, len(answers), flush=True)


if __name__ == "__main__":
    main()
