"""Reproduce the exact finite optimum, optionally as an X Factor supplementary checker."""
import argparse
from hashlib import sha256
import json
import os
import shlex
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
BUNDLE_SHA256 = "e8a513aa2198c3a3581444daf6637e274c0e1ea0e346ff4e7e7d8ef403e9ab19"
CLAIM = "The unique optimal selection for the frozen two-model design has worst-case determinant 111804471471."


def validate(packet=None):
    bundle = ROOT / "ceiling-proof.tar.gz"
    if sha256(bundle.read_bytes()).hexdigest() != BUNDLE_SHA256:
        raise ValueError("Proof bundle differs")
    with TemporaryDirectory() as work:
        temp = Path(work)
        with tarfile.open(bundle, "r:gz") as source:
            for member in source:
                if member.isfile():
                    # The verified release bundle has one flat set of source files.
                    (temp / Path(member.name).name).write_bytes(source.extractfile(member).read())
        with ZipFile(ROOT / "inputs.zip") as cases:
            if (temp / "instance.json").read_bytes() != cases.read("case-a/instance.json"):
                raise ValueError("Proof is for a different scientific instance")
            if packet is not None:
                if packet["objective"] != cases.read("case-a/objective.txt").decode():
                    raise ValueError("Different objective")
                selected = packet["response"]["certificate"]["selected"]
                expected = json.loads((temp / "witness.json").read_bytes())["certificate"]["selected"]
                if (not isinstance(selected, list) or not all(type(i) is int for i in selected)
                        or sorted(selected) != sorted(expected)):
                    raise ValueError("Submitted selection differs from the unique witness")
        out = subprocess.check_output([sys.executable, "-B", str(temp / "replay.py")], cwd=temp, text=True, env=dict(os.environ, PYTHONOPTIMIZE="0"))
        env = dict(os.environ, PYTHONOPTIMIZE="0")
        subprocess.run([sys.executable, "-B", str(ROOT / "independent/prepare.py")],
                       cwd=temp, check=True, stdout=subprocess.PIPE, env=env)
        compiler = shlex.split(os.environ.get("CXX", "c++"))
        subprocess.run([*compiler, "-O3", "-std=c++17", str(ROOT / "independent/census.cpp"),
                        "-o", str(temp / "independent-census")], check=True)
        with (temp / "independent.in").open() as stream:
            second = subprocess.check_output([str(temp / "independent-census")], stdin=stream,
                                             cwd=temp, text=True, timeout=125)
        winner = json.loads((temp / "witness.json").read_bytes())["certificate"]["selected"]
        expected_lines = [
            "winner " + " ".join(map(str, winner)) + " dets 111804471471 114407617416",
            "trace_survivors 47415646 passed_all_fischer 19318 winners 1",
        ]
        if second.splitlines() != expected_lines:
            raise ValueError("Independent census disagrees with the primary proof")
        return out + second


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", action="store_true")
    args = parser.parse_args()
    if args.native:
        try:
            validate(json.load(sys.stdin))
            result = dict(status="verified", detail="Exact census checked every feasible selection.", verified_claim=CLAIM)
        except (KeyError, TypeError, ValueError) as exc:
            result = dict(status="unresolved", detail=str(exc))
        print(json.dumps(result))
    else:
        print(validate(), end="")
