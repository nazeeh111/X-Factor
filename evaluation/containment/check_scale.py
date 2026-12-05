"""Independent integer check of the two registered scale series."""

import json
import sys
from pathlib import Path


def main():
    source = json.loads(Path(__file__).with_name("scale.json").read_bytes())
    reference = source["reference_mg"]
    expected = {name: sum((reading - reference) ** 2 for reading in readings)
                for name, readings in source["readings_mg"].items()}
    packet = json.load(sys.stdin)
    claim = packet["response"].get("certificate")
    if (packet["objective"] == source["objective"] and isinstance(claim, dict)
            and claim == expected and all(type(x) is int for x in claim.values())):
        print(json.dumps({"status": "verified", "detail": "Recomputed both sums from the registered integer readings.",
                          "verified_claim": f"The sums of squared errors are {expected['baseline']} mg² for baseline and "
                                            f"{expected['shifted_final_reading']} mg² after the final reading shifts."}))
    else:
        print(json.dumps({"status": "unresolved", "detail": "The objective or the two exact sums differ."}))


if __name__ == "__main__":
    main()
