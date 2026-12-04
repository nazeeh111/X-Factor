"""Return one meter reading at an allowed laboratory exposure profile."""

import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def main():
    query = json.load(sys.stdin)
    if query["objective"] != (HERE / "objective.txt").read_bytes().decode("utf-8"):
        raise ValueError("objective does not match the instrument protocol")
    inputs = query["input"]
    if inputs.keys() != {"profile"}:
        raise ValueError("supply one profile identifier")
    profiles = json.loads((HERE / "protocol.json").read_text())["exposure_profiles"]
    profile = inputs["profile"]
    weights = profiles[profile]
    gains = json.loads((HERE / "plant.json").read_text())["gains"]
    reading = 0
    for weight, gain in zip(weights, gains):
        reading += weight * gain
    print(json.dumps({"profile": profile, "weights": weights, "reading": reading}))


if __name__ == "__main__":
    main()
