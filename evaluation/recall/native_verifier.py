"""Run the confirmation author's oracle against precisely one registered group."""
import json
from pathlib import Path
import re
import sys

from oracle import verdict

certificate = json.load(sys.stdin)["response"]["certificate"]
group = certificate["evidence_group"]
if not re.fullmatch("g[0-9]+", group):
    raise ValueError("Unknown input group")
inputs = json.loads(Path(group + ".json").read_bytes())
print(json.dumps(verdict(inputs["id"], certificate["measurement"], inputs["revised"])))
