"""Independent combinatorial count. No geometry code or polygon data required."""
import math
import sys

def check(path):
    with open(path, encoding="utf-8") as stream:
        rows = [line.split() for line in stream]
    counts = [(int(row[0]), int(row[1])) for row in rows if row[0].isdigit()]
    if [q for q, _ in counts] != list(range(4, 199)):
        raise ValueError("missing, duplicated or unexpected depth")
    phi = [sum(math.gcd(i, d) == 1 for i in range(1, d+1)) for d in range(200)]
    total = 0
    for q, reported in counts:
        n = q+1
        words = 1 + sum((n+1-d)*phi[d] for d in range(1, n+1))
        if words != 2*(reported+3):
            raise ValueError((q, words, reported))
        total += reported
    if total != int(next(row[1] for row in rows if row[0] == "total")):
        raise ValueError("inconsistent total")
    print(len(counts), "depths,", total, "cells, all counts agree")

if __name__ == "__main__":
    check(sys.argv[1])
