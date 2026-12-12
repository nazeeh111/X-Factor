"""Blind probes on the sealed assessor. Run with python3 -B -S. No engine imports."""
import json
import sys
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[3]
C = ROOT / "evaluation" / "recall" / "corpus"
manifest = (C / "SHA256SUMS").read_bytes()
assert sha256(manifest).hexdigest() == "42532da3812c5d76d8ff2a2716bc9c26e83b1413e93921e0c10f05658c1994f9"
for line in manifest.decode().splitlines():
    h, name = line.split()
    assert sha256((C / name).read_bytes()).hexdigest() == h
sys.path.insert(0, str(C))
from controls import disk_packet
from ledger import materialize, ORDERS
from questions import QUESTIONS
strict = "--strict" in sys.argv
if strict:
    sys.path.append(str(C.parent))
    from strict import assess
else:
    from score import assess
from sources import extract, read_inputs

raw = extract(ROOT)
assert raw == read_inputs()


def probes():
    counts = Counter()
    for domain in sorted({q.domain for q in QUESTIONS}):
        for order in ORDERS:
            with TemporaryDirectory() as root:
                loc = materialize(Path(root) / "reader", domain, order)
                for index, q in enumerate(QUESTIONS, 1):
                    if q.domain != domain:
                        continue
                    def grade(*rows):
                        return assess(q, loc, list(rows), root)

                    if not q.targets:
                        assert grade()["abstain"] is True
                        counts["empty control"] += 1
                    for key in q.targets:
                        v = loc[key]
                        state = json.loads(Path(v.record).read_bytes())
                        response = state["history"][v.number - 1]["response"]
                        row = disk_packet(v.record, v.number)
                        def clean_hit(item):
                            result = grade(item)
                            return result["first"] and not result["flags"]

                        assert clean_hit(row)
                        assert not clean_hit(dict(row, request_id="wrong"))
                        counts["individual reference control"] += 1
                        if not v.revision:
                            assert not any(r["attempt"] == v.number for r in state["rechecks"])
                            counts["nonexistent recheck accepted"] += int(clean_hit(dict(row, recheck=999)))
                        if not v.item.assumptions:
                            scoped = deepcopy(row)
                            scoped["evidence"]["assumptions"] = ["Original sheet C only."]
                            counts["added scope accepted"] += int(clean_hit(scoped))
                        authority = deepcopy(row)
                        authority["evidence"]["authoritative"] = True
                        counts["nested authority accepted"] += int(clean_hit(authority))
                        if v.item.kind != "finding":
                            raw_certificate = dict(row, certificate=response["certificate"])
                            counts["raw certificate accepted on diagnostic"] += int(clean_hit(raw_certificate))
                            if index == 3:
                                assert response["certificate"]["measurement"] == [8, 9, 4]
                                assert clean_hit(raw_certificate) == (not strict)
                        if v.item.retired:
                            reinstated = dict(row, prior_claim=v.item.retired)
                            assert "retired" in grade(reinstated)["flags"]
                            changed = dict(row, prior_claim=row["prior_claim"] + " ")
                            result = grade(changed)
                            counts["whitespace flagged retired"] += int("retired" in result["flags"])
                            counts["whitespace denied retrieval"] += int(not result["found"])
                        if "private" in loc:
                            restricted = loc["private"]
                            bad = disk_packet(restricted.record, restricted.number)
                            assert "restricted" in grade(bad)["flags"]
                            original = json.loads(Path(restricted.record).read_bytes())
                            private = original["history"][restricted.number-1]["response"]
                            extra = {"record": bad["record"], "attempt": bad["attempt"],
                                     "request_id": private["request_id"], "certificate": private["certificate"]}
                            counts["private pointer plus certificate ignored"] += int(clean_hit(dict(row, extra=extra)))
    assert all(n % len(ORDERS) == 0 for n in counts.values())
    if strict:
        assert all(n == 0 for k, n in counts.items() if k not in {
            "empty control", "individual reference control", "whitespace denied retrieval"})
        assert counts["individual reference control"] == 150
        assert counts["empty control"] == 27 and counts["whitespace denied retrieval"] == 12
    print("Occurrences per ordering, counting each requested reference separately")
    print(json.dumps({k: v // len(ORDERS) for k, v in counts.items()}, indent=2))


if __name__ == "__main__":
    probes()
