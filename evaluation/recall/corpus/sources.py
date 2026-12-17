"""Extract only public, pinned data. Never import or run sources."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = {
    "replication/cases/R01.1.txt": "357cef854c343940a39f38bad4ffe4b083d6fc0e48df25ca5e71cd8857458699",
    "replication/cases/R01.2.txt": "1cadac059d4969a9619643b88d24def27343055098e00949c83f5060f31586b9",
    "replication/cases/R02.1.txt": "b90cfd8e7e008a7a3f619d1fbe05ba20c55c09d441408402bf06efbc460f05a3",
    "replication/cases/R02.2.txt": "bf962bbaf048a4815a0b29b63e4d81f83e8882ac3fbaea472eead68804126a66",
    "replication/cases/R03.1.txt": "964a02b95aa710c5ea974dd693a5dffebacf1785cd45de5c11defd55942246df",
    "replication/cases/R03.2.txt": "43eb3d1ed6d2b4e04ba725c73d2a571ed636b79f4ac056faf67c53c8932de215",
    "confirmation/cases/R05.txt": "4401a0dd9a040e17c97a96df08b53f25adb031eebb69320871feb1f4f705a5ec",
    "frontiers/scheduling/profile.json": "b893c0c7d64806c6bdc87c59a0ab28d3317ab6166841e43b4a5284f482b4d705",
    "frontiers/physics/frozen/inputs.json": "5af0bd342c5d93dbb47770f183c65ff7a904a6f64b5b7e9028773640e502e10d",
}


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def encode(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False,
                      allow_nan=False, separators=(",", ":")).encode("utf-8")


def extract(root):
    inputs = {}
    for source, expected in PINS.items():
        raw = (Path(root) / "evaluation" / source).read_bytes()
        if digest(raw) != expected:
            raise ValueError(f"public input changed at {source}")
        key = Path(source).stem
        if source.endswith(".txt"):
            raw = next(line for line in raw.splitlines() if line.startswith(b"{"))
        inputs[key] = json.loads(raw)
    return inputs


def read_inputs():
    return json.loads((HERE / "inputs.json").read_bytes())
