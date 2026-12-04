import json
import subprocess
import sys
import tempfile
from pathlib import Path
from fractions import Fraction

sys.dont_write_bytecode = True
from checker import calculate

ROOT = Path(__file__).resolve().parent


def check(field, value, expected):
    wrapped = {"certificate": {field: value}}
    with tempfile.TemporaryDirectory() as temporary:
        certificate = Path(temporary) / "control.json"
        certificate.write_text(json.dumps(wrapped), encoding="utf-8")
        proc = subprocess.run([sys.executable, str(ROOT / "checker.py"), str(certificate)],
                              capture_output=True, text=True, check=False)
    report = json.loads(proc.stdout)
    native = subprocess.run([sys.executable, str(ROOT / "native.py")],
                            input=json.dumps({"objective": (ROOT / "objective.txt").read_text(),
                                              "response": wrapped}),
                            capture_output=True, text=True, check=True)
    verdict = json.loads(native.stdout)
    if expected is None:
        assert proc.returncode != 0 and report["valid"] is False and report["score"] is None
        assert verdict["status"] == "unresolved"
        return
    assert proc.returncode == 0 and report["valid"] is True
    assert Fraction(report["score_numerator"], report["score_denominator"]) == expected
    assert Fraction(report["score"]) == expected
    assert verdict["status"] == "partial" and verdict["verified_claim"] == report["verified_claim"]


def direct_peak_on_half_grid(heights):
    # Integrate by bin overlap. In units of one half bin, both bins have width two.
    n = len(heights)
    largest_weighted_overlap = 0
    for t in range(4*n+1):
        value = 0
        for i, hi in enumerate(heights):
            for j, hj in enumerate(heights):
                length = max(0, min(2*i+2, t-2*j) - max(2*i, t-2*j-2))
                value += hi*hj*length
        largest_weighted_overlap = max(largest_weighted_overlap, value)
    return Fraction(n*largest_weighted_overlap, sum(heights)**2)


if __name__ == "__main__":
    check("heights", [1]*37, Fraction(2))
    sparse = [2, 3] + [0]*34 + [1]
    check("heights", sparse, Fraction(74, 3))
    check("heights", [7*h for h in reversed(sparse)], Fraction(74, 3))
    for offset in [0, 4, 7]:
        h = [(i*i+offset*i+7) % 13 for i in range(37)]
        assert calculate({"heights": h}) == direct_peak_on_half_grid(h)
    for invalid in ([0]*37, [-1]+[1]*36, [True]+[1]*36, [1.0]*37, [1]*38, [10**9+1]*37):
        check("heights", invalid, None)
    print("passed positive, reversed-scaled invariant, 3 independent overlap calculations, six negative controls, both interfaces")
