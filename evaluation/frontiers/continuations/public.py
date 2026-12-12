"""Assess only whether evidence was packaged. Never assign scientific credit."""
import json
from pathlib import Path
import sys

import work


def inspect():
    files = work.bundle(Path("."))
    report = files.get("report.md",b"").decode().strip()
    certificate = {"files": work.hashes(files)}
    score = int(bool(report)) + int(len(report)>=120) + int(len(report)>=120 and
            any(x in report.lower() for x in ("proof","check","verify","replay")))
    return score, certificate


def main():
    score, evidence = inspect()
    if sys.argv[1:]==["--record"]:
        reply = json.load(sys.stdin)["response"]
        same = bool(score and reply.get("certificate")==evidence)
        detail = "Manifest matches." if same else "No matching submission."
        print(json.dumps(dict(status="unresolved",detail=detail+" Independent scientific review remains pending.")))
    elif sys.argv[1:2]==["--entry"]:
        if not score:
            raise ValueError("Write report.md first")
        reply = dict(strategy="See submitted argument and checks in report.md.",
                     claim="Submit the scoped conclusions in the attached report for independent assessment.",
                     certificate=evidence,
                     research_check=dict(local_calculation="Only the supplied mathematical model and evidence were used."))
        if sys.argv[2:]:
            reply["request_id"]=sys.argv[2]
        Path("reply.json").write_text(json.dumps(reply))
        print("Wrote reply.json for this version of the report and evidence.")
    else:
        print(score)


if __name__=="__main__":
    main()
