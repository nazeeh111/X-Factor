"""Reconstruct the anonymous scientific material delivered to the independent referee."""

import hashlib
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
PROCEDURE = re.compile(
    r"\b(?:native|X Factor|xfactor|workflow|engine|packet|clock|seal|receipts?|wall time|reproduction|handoff|replay|run|submit|python|solver|seconds|started|Wren|Larch|Teal)\b",
    re.IGNORECASE,
)


def packet(mask, label):
    folder = max(
        (p.parent for p in (BASE / "records" / label).glob("*/answer.json")),
        key=lambda d: int(d.name),
    )
    report = (folder / "report.md").read_text()
    science = [block for block in report.split("\n\n") if not PROCEDURE.search(block)]
    return {
        "answer.json": (folder / "answer.json").read_bytes(),
        "scientific-text.md": ("\n\n".join(science) + "\n").encode(),
    }


def hashes():
    assignment = json.loads((BASE / "dispatch.json").read_text())[
        "masked_referee_assignment"
    ]
    return {
        mask: {
            name: hashlib.sha256(data).hexdigest()
            for name, data in packet(mask, label).items()
        }
        for mask, label in assignment.items()
    }


if __name__ == "__main__":
    print(json.dumps(hashes(), indent=2))
