from fractions import Fraction
import json
from pathlib import Path

output = Path("run/work/seeds.txt")
output.parent.mkdir(parents=True, exist_ok=True)
with output.open("w") as f:
    for name in ("d5", "l5", "q5", "r5"):
        seed = json.loads(Path(f"seed_{name}.json").read_text())
        for row in seed["coordinates"]:
            print(*(float(Fraction(value)) for value in row), file=f)
