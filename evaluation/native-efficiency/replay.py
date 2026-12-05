"""Reproduce all archived numerical grades and check the pinned trial inputs."""
import hashlib
import json
from pathlib import Path

from judge import BASE
from observer import replay


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    results = json.loads((BASE/"results.json").read_text())
    for name, sha in results["frozen_input_sha256"].items():
        assert digest(BASE/name) == sha, name
    for run in results["runs"]:
        name = run["record"]
        record = BASE/"records"/name
        for key, sha in run["artifact_sha256"].items():
            assert digest(record/key) == sha, (name,key)
        if run["machine_status"] == "pass":
            replay(record)
            print(f"{name}: solver, independent checker, cases and tamper test passed")
        else:
            print(f"{name}: recorded {run['machine_status']}; no validated endpoint")
    print("Wall clock is historical. Replay times are not substituted.")


if __name__ == "__main__":
    main()
