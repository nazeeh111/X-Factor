"""Test constant-step row/column progressions of Brent–Yedidia's words."""
from math import gcd
import json
from pathlib import Path

from check import determinant, matrix


def main():
    published = json.loads(Path(__file__).with_name("published.json").read_text())
    winners = {"overall": None, "larger_order": None}
    tested = 0
    for kind, entries in published.items():
        for order, entry in entries.items():
            n = int(order)
            bits = format(int(entry["word"]), f"0{n}b")
            # Steps u and -u at paired offsets give transposed matrices.
            for u in range(1, (n + 1) // 2):
                if gcd(n, u) != 1:
                    continue
                word = [2 * int(bits[(i * u) % n]) - 1 for i in range(n)]
                for offset in range(n):
                    det = abs(determinant(matrix(word, 23, offset)))
                    tested += 1
                    row = dict(kind=kind, order=n, word=entry["word"],
                               step=u, offset_after_decimation=offset, abs_det=det)
                    for scope in (["overall", "larger_order"] if n > 23 else ["overall"]):
                        if winners[scope] is None or det > winners[scope]["abs_det"]:
                            winners[scope] = row
    report = {"count": tested, **winners}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
