"""Regenerate and verify a finite-local elliptic curve witness using exact arithmetic."""
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent


def load_json(filename):
    return json.loads((HERE / filename).read_text())


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def main():
    construct = run_path(str(HERE / "construct_witness.py"))["construct"]
    checker = run_path(str(HERE / "check_witness.py"))["check"]
    target = load_json("target.json")
    fixed = load_json("witness.json")
    parameter, certificate = construct(target)
    require(
        fixed == {"parameter": parameter, "certificate": certificate},
        "The regenerated witness differs from the fixed input.",
    )

    cases = load_json("controls.json")["cases"]
    require(len(cases) == 5 and cases[0]["certificate"] == certificate, "Bad control fixture.")
    expected_errors = {
        "distinct but dependent valid points": "fail independence",
        "wrong local square class": "not a square in Q_2",
        "off-curve point": "point is not on the curve",
    }
    checked = None
    for case in cases:
        try:
            finding = checker(case["certificate"], target)
        except ValueError as error:
            finding = {"status": "unresolved", "detail": str(error)}
        name = case["name"]
        require(finding["status"] == case["expected_status"], f"Unexpected result for {name}.")
        if name == "wrong local square class":
            wrong = case["certificate"]
            d = wrong["d"]
            require(all(y*y == x**3-d*d*x for x, y in wrong["points"]),
                    "The wrong-square-class control must retain valid rational points.")
        if name in expected_errors:
            require(expected_errors[name] in finding["detail"], f"Unexpected failure for {name}.")
        if case["certificate"] == certificate:
            checked = finding
        print(f"PASS  {name}")

    require(checked is not None and checked["status"] == "verified", "Missing witness check.")
    print(f"Prescribed primes {', '.join(map(str, target))}")
    print(f"Auxiliary descent primes {', '.join(map(str, certificate['descent_primes']))}")
    print("Fixed witness reproduced. Common root number +1 by the classical formula.")
    print("Base ranks are zero. Both twist ranks are at least two by the stated theorem dependencies.")


if __name__ == "__main__":
    main()
