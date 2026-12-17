"""Check both 114-vertex controls directly from the masks used by the submitted program."""
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cube"))
import boundary
from controls import RECORD, adjacent, check, counts, forest, path, split


def read_controls():
    code = (HERE / "verify.cpp").read_text().split("void control(){")[1]
    parts = re.findall(r"W (\w+)=W\((\d+)ULL\)\|\(W\((\d+)ULL\)<<64\);", code)
    check(len(parts) == 5, "Control format changed")
    return {label: boundary.unpack(int(low), int(high)) for label, low, high in parts}


def main():
    masks = read_controls()
    old_a = boundary.unpack(0xe41b1be41be4e403, 0x1be4e41be41b1be4)
    old_b = boundary.unpack(0x1be4c413e40b2918, 0xe41b1be41be4c413)
    vertices = old_a | {v + 128 for v in old_b}
    check(forest(vertices, 8) and len(vertices) == 118, "Missing parent fixture")
    for vertex in [136, 10, 14, 15]:
        vertices.remove(vertex)
    a, b = split(vertices, 7)
    check((a, b) == (masks["a"], masks["b"]), "Positive fixture differs")
    check(forest(vertices, 8) and len(vertices) == 114, "Not an induced forest")
    check(all(adjacent(vertices, v, 8) for v in vertices), "Unexpected isolate")
    edges = counts(vertices, 8)
    check((sum(edges), edges[-1], min(edges)) == (86, 1, 1), "Wrong width")
    check((sum(counts(a, 7)), sum(counts(b, 7))) == (43, 42), "Wrong layer")
    check((masks["layer"], masks["j"], masks["free"]) ==
          (boundary.A, boundary.J, boundary.G), "Negative fixture differs")
    need = 57 - len(masks["j"]) - len(masks["free"])
    check((need, len(boundary.eligible(masks["free"]))) == (12, 6), "Wrong contact count")
    check(len(path(RECORD)) == 192, "Published path witness")
    print("191-edge witness, genuine 114-vertex forest, and 6 available of 12 required contacts pass.")


if __name__ == "__main__":
    main()
