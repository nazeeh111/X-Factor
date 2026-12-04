from fractions import Fraction
import json
from pathlib import Path

folder = Path("run/work")
folder.mkdir(parents=True, exist_ok=True)
for name in ("d5", "l5", "q5", "r5"):
    coordinates = json.loads(Path(f"seed_{name}.json").read_text())["coordinates"]
    (folder / f"{name}.txt").write_text("\n".join(" ".join(str(float(Fraction(x))) for x in row)
                                                     for row in coordinates) + "\n")
