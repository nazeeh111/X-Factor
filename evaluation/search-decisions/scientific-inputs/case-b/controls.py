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


def modular_determinant(rows, p):
    n = len(rows)
    a = [[x % p for x in row] for row in rows]
    product = 1
    for k in range(n):
        row = next((i for i in range(k, n) if a[i][k]), None)
        if row is None:
            return 0
        if row != k:
            a[k], a[row] = a[row], a[k]
            product = -product
        pivot = a[k][k]
        product = product*pivot % p
        inverse = pow(pivot, -1, p)
        for i in range(k+1,n):
            factor = a[i][k]*inverse % p
            a[i][k:] = [(x-factor*y) % p for x,y in zip(a[i][k:], a[k][k:])]
    return product % p


if __name__ == "__main__":
    import random
    from checker import determinant
    signs = [1]*45
    signs[22] = -1
    check("diagonals", signs, 21*2**22)
    check("diagonals", [-x for x in signs], 21*2**22)
    check("diagonals", [1]*45, 0)
    for seed in range(4):
        rng = random.Random(seed)
        d = [rng.choice([-1, 1]) for i in range(45)]
        matrix = [[d[22+j-i] for j in range(23)] for i in range(23)]
        exact = determinant(matrix)
        # The modulus product exceeds twice Hadamard's upper bound on |determinant|.
        for prime in [1000000007, 1000000009]:
            assert exact % prime == modular_determinant(matrix, prime)
        assert exact*exact <= 23**23
        check("diagonals", d, abs(exact))
        check("diagonals", d[::-1], abs(exact))
    for invalid in ([1]*44, [0]+[1]*44, [True]+[1]*44, [1.0]*45):
        check("diagonals", invalid, None)
    print("passed algebraic, sign, singular and transpose controls, 4 independent two-prime calculations, four negative controls, both interfaces")
