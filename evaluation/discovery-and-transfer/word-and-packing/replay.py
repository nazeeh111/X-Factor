"""Recheck each checkpoint with two independent exact verifiers."""
from fractions import Fraction
from pathlib import Path
import hashlib
import json
from zipfile import ZipFile

import grade
import independent

ROOT = Path(__file__).resolve().parent

def main():
    receipts = json.loads((ROOT / "receipts.json").read_text())
    with ZipFile(ROOT / "witnesses.zip") as archive:
        replay(receipts, archive)


def replay(receipts, archive):
    for run in receipts:
        case = run["case"]
        primary = grade.word_score if case == "word" else grade.packing_score
        secondary = independent.check_word if case == "word" else independent.check_packing
        scores = []
        for checkpoint in run["checkpoints"]:
            path = Path(checkpoint["file"])
            data = archive.read(path.name)
            if hashlib.sha256(data).hexdigest() != path.stem:
                raise ValueError(f"Checkpoint checksum mismatch: {path.name}")
            if not 0 <= checkpoint["seconds"] <= run["wall_limit"]:
                raise ValueError("Checkpoint outside allowed time")
            methods = []
            for check in (primary, secondary):
                try:
                    methods.append(Fraction(check(json.loads(data))))
                except (TypeError, ValueError, KeyError, ArithmeticError):
                    methods.append(None)
            if methods[0] != methods[1]:
                raise ValueError(f"Verifiers disagree on {path.name}")
            if methods[0] is not None:
                scores.append((methods[0], checkpoint["seconds"]))
        best = min(scores) if scores else (None, None)
        print(run["phase"], run["case"], run["arm"], "best", best[0], "first at", best[1], "seconds")

if __name__ == "__main__":
    main()
