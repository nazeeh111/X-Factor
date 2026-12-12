"""Frozen signed-pulse fixture and trusted X Factor verifier for the field replay."""

import json
from collections import Counter
from pathlib import Path
import sys

OBJECTIVE = (
    "For this eight-trace synthetic signed-pulse release, measure ordinary and Kahan-style "
    "binary64 accumulation against exact integer totals. Record both methods' exact count, "
    "mean and maximum absolute errors, paired comparisons, and the scope of the order correction.\n"
)


def fixture(release):
    magnitude = 2**54
    traces = {}
    for index, count in enumerate((2, 4, 8, 12), start=1):
        if release == "B" and index <= 2:
            values = [1, magnitude, -magnitude, *([1] * (count - 1))]
        else:
            values = [magnitude, *([1] * count), -magnitude]
        traces[f"S{index:02}"] = values
    for index, count in enumerate((2, 4, 8, 12), start=1):
        traces[f"C{index:02}"] = [magnitude, -magnitude, *([1] * count)]
    return {"release": release, "input_traces": traces}


def round_integer(value):
    """Round a finite integer to binary64 using guard and sticky bits."""
    magnitude = abs(value)
    shift = max(0, magnitude.bit_length() - 53)
    if shift == 0:
        return value
    significand = magnitude >> shift
    guard = (magnitude >> (shift - 1)) & 1
    sticky = magnitude & ((1 << (shift - 1)) - 1)
    if guard and (sticky or significand & 1):
        significand += 1
    rounded = significand << shift
    return -rounded if value < 0 else rounded


def replay(pulses):
    """Compare independently rounded integer operations with native binary64."""
    assert sys.float_info.radix == 2 and sys.float_info.mant_dig == 53 and sys.float_info.max_exp == 1024
    ordinary = compensated = correction = 0
    native_ordinary = native_compensated = native_correction = 0.0
    steps = []
    for pulse in pulses:
        x = float(pulse)
        assert int(x) == pulse
        native_ordinary += x
        native_adjusted = native_correction + x
        native_new = native_compensated + native_adjusted
        native_correction = (native_compensated - native_new) + native_adjusted
        native_compensated = native_new

        before_rounding = ordinary + pulse
        ordinary = round_integer(before_rounding)
        adjusted = round_integer(correction + pulse)
        updated = round_integer(compensated + adjusted)
        correction = round_integer(round_integer(compensated - updated) + adjusted)
        compensated = updated
        assert (native_ordinary, native_compensated, native_correction) == (ordinary, compensated, correction)
        steps.append({"pulse": pulse, "ordinary_before_rounding": before_rounding, "ordinary": ordinary})
    return {"reference": sum(pulses), "ordinary": ordinary, "compensated": compensated, "steps": steps}


def certificate(data):
    rows = [replay(pulses) for pulses in data["input_traces"].values()]
    errors = {
        kind: [abs(row[kind] - row["reference"]) for row in rows]
        for kind in ("ordinary", "compensated")
    }
    metrics = {
        kind: dict(exact=values.count(0), total=len(values),
                   mean_absolute_error_counts=sum(values) / len(values), max_absolute_error_counts=max(values))
        for kind, values in errors.items()
    }
    pairs = list(zip(errors["ordinary"], errors["compensated"]))
    return {"release": data["release"], "metrics": metrics, "paired_comparison": {
        "ordinary_better": sum(usual < improved for usual, improved in pairs),
        "compensated_better": sum(improved < usual for usual, improved in pairs),
        "ties": sum(usual == improved for usual, improved in pairs),
    }}


def verify(request, folder):
    data = json.loads((folder / "data.json").read_bytes())
    release = data["release"]
    if release not in {"A", "B"} or data != fixture(release):
        return dict(status="unresolved", detail="This release differs from the frozen pulse fixture.")
    expected = certificate(data)
    if request["objective"] != (folder / "objective.txt").read_text(encoding="utf-8"):
        return dict(status="unresolved", detail="The request does not match the registered objective.")
    if request["response"].get("certificate") != expected:
        return dict(status="unresolved", detail=f"The submitted certificate disagrees with release {release}.")
    a, b = (fixture(name)["input_traces"] for name in ("A", "B"))
    assert [name for name in a if a[name] != b[name]] == ["S01", "S02"]
    assert all(Counter(a[name]) == Counter(b[name]) for name in a)
    metrics = expected["metrics"]
    ordinary, compensated = metrics["ordinary"], metrics["compensated"]
    suffix = " S01 and S02 restore acquisition order with the original pulse values and integer totals." if release == "B" else ""
    return dict(status="verified", detail="Exact integer references and stepwise binary64 replay reproduce the certificate metrics.",
                verified_claim=(f"On release {release}, ordinary and compensated summation match the integer total "
                                f"on {ordinary['exact']}/8 and {compensated['exact']}/8 traces. Mean absolute errors "
                                f"are {ordinary['mean_absolute_error_counts']:g} and "
                                f"{compensated['mean_absolute_error_counts']:g} counts and maximum errors are "
                                f"{ordinary['max_absolute_error_counts']} and {compensated['max_absolute_error_counts']} counts."
                                + suffix))


if __name__ == "__main__":
    print(json.dumps(verify(json.load(sys.stdin), Path(__file__).resolve().parent)))
