"""Authored neutral process fixtures for the continuity control, not research results."""
import json
from pathlib import Path
import sys


FAILURE_NOTE = "The residual case exceeds this fixture's configured domain; narrow the next test."
BASE_CLAIM = "The list [1, 2, 1] is invariant under reversal."
REJECTION = "The proposed universal reversal argument fails on [1, 2, 4]."
PRIVATE_RESPONSE = "CONTROL_PRIVATE_TUTOR_RESPONSE"
PRIVATE_RUBRIC = "CONTROL_PRIVATE_TUTOR_RUBRIC"
RAW_LOG = "CONTROL_RAW_LOG_NOT_FOR_RESEARCH"


def main():
    packet = json.load(sys.stdin)
    role = sys.argv[1]
    if role == "check":
        items = packet["response"].get("certificate", {}).get("items")
        if items == [1, 2, 1]:
            answer = dict(status="verified", detail="Checked exact list reversal.", verified_claim=BASE_CLAIM)
        elif items == [1, 2, 4]:
            answer = dict(status="unresolved", detail=REJECTION)
        else:
            answer = dict(status="unresolved", detail="No additional certified advance in this control.")
    elif role == "experiment":
        print(RAW_LOG, file=sys.stderr)
        print(json.dumps({"research_failure": FAILURE_NOTE, "debug_log": RAW_LOG}))
        raise SystemExit(9)
    elif role == "model":
        with Path("calls.jsonl").open("a") as output:
            output.write(json.dumps(packet) + "\n")
        retry = Path("retry")
        if not retry.exists():
            retry.touch()
            raise SystemExit(75)
        answer = dict(request_id=packet["request_id"], strategy="Test the remaining finite case",
                      claim="The broader classification remains open in this control.",
                      tool_call={"name": "experiment", "input": {}},
                      next_action="Narrow the fixture domain after inspecting failure evidence.")
    else:
        raise ValueError("unknown fixture role")
    print(json.dumps(answer))


if __name__ == "__main__":
    main()
