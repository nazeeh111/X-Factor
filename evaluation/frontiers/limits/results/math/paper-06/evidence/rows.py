"""Transfer the distance exclusion to each supplied 342-term row."""
from pathlib import Path

def integers(text):
    return frozenset(map(int, text.split()))

P = integers(Path("support/engelsma.txt").read_text())
assert len(P) == 343
lines = Path("support/optimal342.txt").read_text().splitlines()
rows = [integers(line) for line in lines if line.strip()]
assert len(set(rows)) == len(rows) == 16
for index, Y in enumerate(rows, 1):
    assert len(Y) == 342 and min(Y) == 0 and max(Y) == 2328
    # A large overlap is enough. The selected alignment need not be optimal.
    count, direction, shift = max(
        (sum(shift+direction*x in P for x in Y), direction, shift)
        for direction in (-1,1)
        for shift in (range(-100,102,2) if direction==1 else range(2240,2442,2))
    )
    print(index, direction, shift, count, 'unmatched', 342-count)
