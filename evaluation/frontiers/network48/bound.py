"""Rebuild the finite graph check. Its mathematical reduction remains an assumption."""
from hashlib import sha256
import json
from pathlib import Path
from subprocess import PIPE, run
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
PINS = {
    "edge.txt": "2c3b9bdb2c6f262651d12ecc02f93648a2e5459594d32cc379ab74489fb72f3d",
    "square.md": "799477a702dd7d5b0bd1c21a588accfdf1dd541fefa8b262f45c11e30a7c5695",
    "pent.md": "3b6cd5221e809bb017dd5d17f280dcc0fbd6816873137e1eb64e2f5c283aa6f1",
    "argument.md": "14d569e1681e282ae7fbcdc1fe2c21a320fecc77fa0fecfa7a99658d4e3417ae",
    "check.cpp": "89883c553732f870d879aae272cb750adf476b28d29bb2fe08ec09bb11ae74f0",
    "counts.txt": "f6f7fd908a74a4d742e70984bcb7af98fd517aa51963372d2b3f0105ae6679db",
}
CLAIM = "A simple undirected graph with maximum degree at most four and diameter at most three has at most 47 vertices."


def mismatch(packet):
    reply = packet["response"]
    if packet.get("premises") or packet["objective"] != (HERE/"edge.txt").read_text():
        return "Unexpected problem or premise."
    # Detached requests carry the certificate and omit the author's prose.
    cert = reply.get("certificate")
    if (reply.get("claim", CLAIM) != CLAIM or not isinstance(cert, dict)
            or type(cert.get("max_vertices")) is not int
            or cert != {"max_vertices": 47, "counts_sha256": PINS["counts.txt"]}):
        return "The proposed bound or counts differ."
    for name, expected in PINS.items():
        if sha256((HERE/name).read_bytes()).hexdigest() != expected:
            return "Changed input needs review in " + name


def verify(packet):
    reason = mismatch(packet)
    if reason:
        return dict(status="unresolved", detail=reason)
    with TemporaryDirectory() as temp:
        exe = Path(temp)/"edges"
        run(["c++", "-O3", "-std=c++17", HERE/"check.cpp", "-o", exe], check=True)
        weak = run([exe, "--omit-leaf-pairs"], capture_output=True)
        if weak.returncode != 2 or b"Unresolved without leaf pairs" not in weak.stderr:
            raise ValueError("Dropping the last check must leave an unresolved case.")
        result = run([exe], stdout=PIPE, check=True)
    if result.stdout != (HERE/"counts.txt").read_bytes():
        raise ValueError("Regenerated counts differ.")
    return dict(status="conditional", verified_claim=CLAIM, assumptions=[
        "The short-cycle reductions in square.md and pent.md hold.",
        "The proof in argument.md covers all cases and check.cpp implements its enumeration faithfully."
    ], detail="All 12 order and cycle-count cases matched, including every branch. The weaker check stopped unresolved.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--verify"]:
        print(json.dumps(verify(json.load(sys.stdin))))
    elif len(sys.argv) == 1:
        packet = dict(objective=(HERE/"edge.txt").read_text(),
                      response=json.loads((HERE/"bound.json").read_bytes()))
        verdict = verify(packet)
        if verdict["status"] != "conditional":
            raise SystemExit(verdict["detail"])
        print(json.dumps(verdict, indent=2))
    else:
        raise SystemExit("Run bound.py on its own, or use --verify with a Z Factor packet.")
