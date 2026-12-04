"""Freeze controls with independent fixed expectations and cross-check both implementations."""
from itertools import combinations
from pathlib import Path
import sys

from grade_cover import grade

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "common"))
from verify import evaluate

incumbent = (here.parent / "common" / "incumbent.txt").read_bytes()
rows = incumbent.splitlines()
relabelled = b"\n".join(
    " ".join(str(86 - int(p)) for p in reversed(row.split())).encode("ascii")
    for row in reversed(rows)
) + b"\n"
deleted = b"\n".join(rows[1:]) + b"\n"
original_block = tuple(map(int, rows[0].split()))
all_others = [set(map(int, row.split())) for row in rows[1:]]
exclusive = sum(
    not any(set(triple) <= other for other in all_others)
    for triple in combinations(original_block, 3)
)
assert exclusive > 0
assert len({pair for other in all_others for pair in combinations(sorted(other), 2)}) == 3570
for data, count, missing in [(incumbent, 75, 0), (relabelled, 75, 0), (deleted, 74, exclusive)]:
    given = evaluate(data)
    independent = grade(data)
    assert (given["blocks"], given["missing_triples"]) == (count, missing)
    assert (independent["blocks"], independent["missing"]) == (count, missing)
    assert independent["primary_improvement"] == 0
    assert given["sha256"] == independent["sha256"]

malformed = [
    b"",
    b"0 " + incumbent.split(b" ", 1)[1],
    b"86 " + incumbent.split(b" ", 1)[1],
    b"6 " + incumbent.split(b" ", 1)[1],
    b"\n".join(rows[1:] + [b" ".join(reversed(rows[1].split()))]),
    b" ".join(rows[0].split()[:-1]) + b"\n" + deleted,
]
for data in malformed:
    for check in (evaluate, grade):
        try:
            check(data)
        except ValueError:
            pass
        else:
            raise AssertionError(f"{check.__module__} accepted malformed bytes")
print(f"9 controls verified by both checkers; 74-block deletion retains all pairs but misses {exclusive} triples")
