"""Create the single prespecified clean-adapter replication instance."""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from generate import build

seed = int.from_bytes(hashlib.sha256(b"frontier resource trial clean adapter replication C").digest()[:4], "big")
fixture, incumbent = build(seed)
dest = HERE.parent / "instances/C"
dest.mkdir(exist_ok=True)
for name, data in (("instance.json", fixture), ("incumbent.json", incumbent)):
    (dest / name).write_text(json.dumps(data, separators=(",", ":")) + "\n")
