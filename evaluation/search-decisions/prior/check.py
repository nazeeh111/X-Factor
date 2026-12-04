"""Check Brent and Yedidia, arXiv:1801.00399v6, Tables 1–4.

Run with Python 3. Each representative is decoded as in section 1.
Also tests sign encodings of the authors' zero-one representatives.
The entry in column j and row i is word[(offset + j - i) % parent_n].
"""
import json
from pathlib import Path


def determinant(a):
    """Row-pivoted fraction-free Bareiss elimination on a fresh matrix."""
    n = len(a)
    sign = previous = 1
    for k in range(n - 1):
        if a[k][k] == 0:
            pivot_row = next((i for i in range(k + 1, n) if a[i][k]), None)
            if pivot_row is None:
                return 0
            a[k], a[pivot_row] = a[pivot_row], a[k]
            sign = -sign
        pivot = a[k][k]
        for i in range(k + 1, n):
            row = a[i]
            for j in range(k + 1, n):
                row[j] = (pivot * row[j] - row[k] * a[k][j]) // previous
        previous = pivot
    return sign * a[-1][-1]


def matrix(word, n, offset=0):
    return [[word[(offset + j - i) % len(word)] for j in range(n)]
            for i in range(n)]


def main():
    published = json.loads(Path(__file__).with_name("published.json").read_text())
    records = []
    for kind in ("sign", "binary"):
        for n in range(23, 54):
            row = published[kind][str(n)]
            bits = [int(char) for char in format(int(row["word"]), f"0{n}b")]
            assert len(bits) == n
            word = [2 * b - 1 for b in bits]
            observed = abs(determinant(matrix(word if kind == "sign" else bits, n)))
            expected = int(row["value"]) * (2 ** (n - 1) if kind == "sign" else 1)
            assert observed == expected, (kind, n, observed, expected)
            for offset in range(n):
                det = determinant(matrix(word, 23, offset))
                records.append({"kind": kind, "parent_order": n, "offset": offset,
                                "parent_word": int(row["word"]), "determinant": det})
    for title, subset in [
        ("all", records),
        ("larger_sign", [r for r in records if r["kind"] == "sign" and r["parent_order"] > 23]),
        ("binary_to_sign", [r for r in records if r["kind"] == "binary"]),
    ]:
        print(title, len(subset), max(subset, key=lambda r: abs(r["determinant"])))
    return records


if __name__ == "__main__":
    main()
