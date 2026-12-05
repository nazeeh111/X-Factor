"""Recheck both transfers, including the immutable first handoff and its correction."""
import json
from pathlib import Path

from judge import BASE, digest
from observe import check, manifest


def main():
    results = json.loads((BASE/"results.json").read_text())
    for name,sha in results["pinned_sha256"].items():
        assert digest(BASE/name) == sha, name
    for arm in results["arms"]:
        root = BASE/"records"/arm["record"]
        for name,sha in arm["artifact_sha256"].items():
            assert digest(root/name) == sha, name
        first = json.loads((root/"timing1.json").read_text())
        second = json.loads((root/"timing2.json").read_text())
        assert first["machine_status"] == second["machine_status"] == "pass"
        assert manifest(root/"phase1") == first["phase1_sha256"] == second["phase1_sha256"]
        for part in (1,2):
            check(root/f"phase{part}",part)
        assert digest(root/"phase1/answer.json") in (root/"phase2/report.md").read_text()
        if arm["record"] == "recorded":
            native = json.loads((root/"native-receipts.json").read_text())
            assert len(native["attempts"]) == 2
            for attempt in native["attempts"]:
                assert attempt["check"]["status"] == "verified"
                assert attempt["linked_evidence"], "missing research evidence"
                for rel,sha in attempt["linked_evidence"].items():
                    assert digest(root/rel) == sha, rel
        print(f"{arm['record']}: both phases replay, reject a corrupted result and preserve the original")
    print("Elapsed times are the originally observed active session times.")


if __name__ == "__main__":
    main()
