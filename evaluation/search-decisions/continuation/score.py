"""Replay order-23 Toeplitz sign certificates in masked deadline snapshots."""
import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re

ORDER = 23
LIMIT = 360
SLOTS = ("A", "B", "C")
HEX = re.compile(r"[0-9a-f]{64}")
PRIMES = (1_000_000_007, 1_000_000_009)


def signs(data):
    obj = json.loads(data)
    if isinstance(obj, dict):
        obj = obj.get("certificate", obj)
    seq = obj.get("diagonals") if isinstance(obj, dict) else None
    if type(seq) is not list or len(seq) != 2 * ORDER - 1:
        raise ValueError("expected 45 diagonal signs")
    if any(type(x) is not int or x not in (-1, 1) for x in seq):
        raise ValueError("expected integer signs +1 or -1")
    return tuple(seq)


def modulo_det(seq, prime):
    rows = [list(seq[start:start + ORDER]) for start in range(ORDER - 1, -1, -1)]
    result = 1
    for j in range(ORDER):
        pivot = next((i for i in range(j, ORDER) if rows[i][j] % prime), None)
        if pivot is None:
            return 0
        if pivot != j:
            rows[j], rows[pivot] = rows[pivot], rows[j]
            result = -result
        result = result * rows[j][j] % prime
        inverse = pow(rows[j][j], -1, prime)
        for i in range(j + 1, ORDER):
            factor = rows[i][j] * inverse % prime
            for k in range(j + 1, ORDER):
                rows[i][k] = (rows[i][k] - factor * rows[j][k]) % prime
    return result


@lru_cache(maxsize=2048)
def determinant(seq):
    p, q = PRIMES
    a, b = (modulo_det(seq, prime) for prime in PRIMES)
    modulus = p * q
    # CRT gives a unique signed determinant by Hadamard's bound.
    assert modulus ** 2 > 4 * ORDER ** ORDER
    value = a + p * (((b - a) * pow(p, -1, q)) % q)
    if 2 * value > modulus:
        value -= modulus
    assert value ** 2 <= ORDER ** ORDER and value % 2 ** (ORDER - 1) == 0
    return abs(value)


def mask(seq):
    return sum(1 << i for i, x in enumerate(seq) if x < 0)


def orbit(center):
    width = len(center)
    full = (1 << width) - 1
    odd = sum(1 << i for i in range(1, width, 2))
    return {mask(seq) ^ flip for seq in (center, center[::-1])
            for flip in (0, odd, full, full ^ odd)}


def assess(data, center_orbit):
    seq = signs(data)
    bits = mask(seq)
    return {
        "sha256": sha256(data).hexdigest(),
        "score": determinant(seq),
        "distance": min((bits ^ target).bit_count() for target in center_orbit),
    }


def clock(value):
    return (type(value) is int and value >= 0) or (type(value) is float and isfinite(value) and value >= 0)


def strongest(candidates):
    candidates = list(candidates)
    best = max((entry["score"] for entry in candidates), default=None)
    return {"score": best, "ties": [entry for entry in candidates if entry["score"] == best]}


def score_slot(folder, center_orbit):
    timing = json.loads((folder / "timing.json").read_bytes())
    if timing["limit_seconds"] != LIMIT or not clock(timing["closed_seconds"]):
        raise ValueError("uncheckable slot timing")
    cutoff = min(LIMIT, timing["closed_seconds"])
    issues = []
    try:
        observations = json.loads((folder / "observations.json").read_bytes())
        if not isinstance(observations, dict):
            raise ValueError("expected digest-to-seconds map")
    except (OSError, ValueError) as exc:
        issue = "observations.json missing or unreadable" if isinstance(exc, OSError) else str(exc)
        issues.append({"source": "observations", "issue": issue})
        observations = {}
    candidates = {}
    final = None
    final_data = None
    final_digest = None
    final_time = timing["final_seconds"]
    final_path = folder / "certificate.json"
    if final_path.is_file():
        final_data = final_path.read_bytes()
        final_digest = sha256(final_data).hexdigest()
        if clock(final_time) and final_time <= cutoff:
            try:
                final = {**assess(final_data, center_orbit), "final_seconds": final_time}
                candidates[final_digest] = final.copy()
            except ValueError as exc:
                issues.append({"source": "final", "sha256": final_digest, "issue": str(exc)})
        else:
            issues.append({"source": "final", "sha256": final_digest, "issue": "uncheckable or late time"})
    else:
        issues.append({"source": "final", "issue": "file missing"})
    counts = Counter()
    for digest, elapsed in sorted(observations.items()):
        if not HEX.fullmatch(digest) or not clock(elapsed):
            status = "invalid digest or clock"
        elif elapsed > cutoff:
            counts["late"] += 1
            continue
        else:
            if digest == final_digest:
                data = final_data
            else:
                path = folder / "observed" / (digest + ".json")
                data = path.read_bytes() if path.is_file() else None
            if data is None:
                status = "observed bytes missing"
            elif sha256(data).hexdigest() != digest:
                status = "observed digest mismatch"
            else:
                try:
                    if digest not in candidates:
                        candidates[digest] = assess(data, center_orbit)
                    candidates[digest]["observed_seconds"] = elapsed
                    counts["verified"] += 1
                    continue
                except ValueError as exc:
                    status = str(exc)
        counts["uncheckable"] += 1
        issues.append({"source": "observed", "sha256": digest, "elapsed": elapsed if clock(elapsed) else None, "issue": status})
    return {
        "cutoff_seconds": cutoff, "final": final,
        "observations": {"listed": len(observations), **counts},
        "best_nonlocal": strongest(x for x in candidates.values() if x["distance"] > 7),
        "issues": issues,
    }


def compare(root, center_data):
    center = signs(center_data)
    center_orbit = orbit(center)
    slots = {}
    for slot in SLOTS:
        try:
            slots[slot] = score_slot(root / slot, center_orbit)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            issue = f"missing or unreadable {Path(exc.filename).name}" if isinstance(exc, OSError) else str(exc)
            slots[slot] = {"final": None, "best_nonlocal": strongest([]), "issues": [{"issue": issue}]}
    primary = strongest({"slot": s, **r["final"]} for s, r in slots.items() if r["final"])
    secondary = strongest({"slot": s, **x} for s, r in slots.items() for x in r["best_nonlocal"]["ties"])
    return {"center": assess(center_data, center_orbit), "slots": slots,
            "primary": primary, "secondary": secondary}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("blind", type=Path, help="directory containing masked slots A, B and C")
    cli.add_argument("center", type=Path, help="frozen incumbent certificate")
    args = cli.parse_args()
    print(json.dumps(compare(args.blind, args.center.read_bytes()), indent=2, allow_nan=False))
