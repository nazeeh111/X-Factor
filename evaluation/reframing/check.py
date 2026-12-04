"""Check gain recovery or a worst-case obstruction by exact finite enumeration."""

from itertools import product
import json
from operator import mul
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def matches(weights, gains):
    return sum(map(mul, weights, gains))


def finding(status, detail, **scope):
    return {"status": status, "detail": detail, **scope}


def evaluate(packet, expected_objective, protocol, plant):
    if packet.get("objective") != expected_objective:
        return finding("unresolved", "The objective does not match the pinned calibration protocol.")
    low, high = protocol["gain_bounds"]
    logged = protocol["commissioning_log"]
    profiles = protocol["exposure_profiles"]

    def feasible(vector):
        return (
            isinstance(vector, (list, tuple))
            and len(vector) == 4
            and all(type(x) is int and low <= x <= high for x in vector)
            and all(matches(row["weights"], vector) == row["reading"] for row in logged)
        )

    possibilities = [gains for gains in product(range(low, high + 1), repeat=4) if feasible(gains)]
    if not feasible(plant):
        raise ValueError("inconsistent instrument fixture")
    response = packet["response"]
    cert = response.get("certificate")
    if not isinstance(cert, dict):
        return finding("unresolved", "Supply an exact certificate object.")

    if cert.keys() == {"collisions"}:
        collisions = cert["collisions"]
        if not isinstance(collisions, dict) or collisions.keys() != profiles.keys():
            return finding("unresolved", "Supply a pair of feasible gain vectors for each allowed profile.")
        for name, pair in collisions.items():
            if not isinstance(pair, list) or len(pair) != 2 or not all(map(feasible, pair)):
                return finding("unresolved", f"Profile {name} lacks two feasible gain vectors.")
            first, second = pair
            if first == second or matches(profiles[name], first) != matches(profiles[name], second):
                return finding("unresolved", f"The witnesses do not collide at profile {name}.")
        return finding(
            "verified",
            "Verified a distinct exact collision under each allowed additional profile.",
            verified_claim="No single allowed exposure guarantees identification of the individual gains.",
        )

    gains = cert.get("gains")
    if not feasible(gains):
        return finding("unresolved", "The proposed gain vector does not fit the bounds and commissioning log.")
    if cert.keys() == {"gains"}:
        count = len(possibilities)
        # Cosmetic rendering difference by serial number, with the same checked claim and data.
        detail = (
            f"Commissioning replay complete. Compatible gain vectors: {count}."
            if response["request_id"].endswith("-1")
            else f"{count} compatible gain vectors found in the commissioning replay."
        )
        return finding(
            "partial",
            detail,
            verified_claim=f"The proposed gains {gains} fit the commissioning log, which admits exactly {count} gain vectors.",
            compatible_gain_vectors=count,
        )
    if cert.keys() != {"gains", "profile", "reading"}:
        return finding("unresolved", "A recovery certificate must give gains, one profile, and its reading.")

    profile = cert["profile"]
    if not isinstance(profile, str) or profile not in profiles:
        return finding("unresolved", "The exposure profile is outside the allowed set.")
    weights = profiles[profile]
    observed = cert["reading"]
    if type(observed) is not int or observed != matches(weights, plant):
        return finding("unresolved", "The claimed reading disagrees with the registered meter.")
    remaining = [value for value in possibilities if matches(weights, value) == observed]
    if remaining != [tuple(gains)]:
        return finding(
            "unresolved",
            f"Enumerating the commissioning set after this measurement leaves {len(remaining)} gain vectors and does not certify the proposed tuple.",
        )
    return finding(
        "verified",
        f"Checked the observed reading at {profile} and eliminated every other admissible gain vector.",
        verified_claim=f"The unique individual gains (A, B, C, D) are {gains}.",
        compatible_gain_vectors=1,
    )


def main():
    objective = (HERE / "objective.txt").read_bytes().decode("utf-8")
    protocol = json.loads((HERE / "protocol.json").read_text())
    plant = json.loads((HERE / "plant.json").read_text())["gains"]
    print(json.dumps(evaluate(json.load(sys.stdin), objective, protocol, plant)))


if __name__ == "__main__":
    main()
