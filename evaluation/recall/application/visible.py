"""Recount observed text in o200k_base. Run with tiktoken, never with an API key."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from analysis import trials, verified_inputs
from supply import compact, read, write
from view import require


def charges(encoder, prepared):
    require(encoder.name == "o200k_base", "Use the same text encoding")
    def length(text):
        return len(encoder.encode_ordinary(text))
    costs = {}
    for _, _, _, run, result in trials(prepared):
        total = dict(opening=0, replies=0, requests=0, submission=0, calculator=0)
        bodies = iter(result["bodies"])
        for event in run["events"]:
            command, body = event["request"]
            if command == ["finish"]:
                total["submission"] += length(body)
            else:
                total["requests"] += length(compact(event["request"]))
            if "sent" in event and event["ack"] == "ok " + event["sha256"]:
                section = ("opening" if command == ["start"] else
                           "calculator" if command == ["calc"] else "replies")
                total[section] += length(next(bodies))
        require(next(bodies, None) is None, "Incorrect delivered bodies")
        costs[run["slot"]] = total
    return costs


if __name__ == "__main__":
    import tiktoken
    target = HERE / "visible.json"
    observed = charges(tiktoken.get_encoding("o200k_base"), verified_inputs()[1])
    if sys.argv[1:] == ["--record"]:
        write(target, observed)
    elif sys.argv[1:] or read(target) != observed:
        raise ValueError("Visible token accounting differs")
    print(len(observed), "sets of visible tokens recomputed")
