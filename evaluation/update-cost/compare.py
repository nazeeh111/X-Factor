"""Lossless vs lossy return messages on recorded controller packets."""
from hashlib import sha256
import argparse
import gzip
import subprocess
import json
import sys
from pathlib import Path
from time import process_time_ns

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from integrations.continuation import changes, expand

INPUT = ROOT / "evaluation" / "policies" / "results"


def wire(data):
    return json.dumps(data, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()


def pairs():
    with gzip.open(INPUT/"feedback.jsonl.gz") as f:
        for row in json.loads((INPUT/"receipts.json").read_bytes()):
            last = None
            arm = row["plan"]["arm"]
            for event in row["feedback"]:
                raw = f.readline().removesuffix(b"\n")
                if sha256(raw).hexdigest() != event["sha256"]:
                    raise ValueError("Unexpected message")
                packet = json.loads(raw)["prompt"]
                if packet and arm in ("revised", "frozen"):
                    current = json.loads(packet)
                    yield arm, last, current
                    last = current
        if f.read():
            raise ValueError("Unexpected extra message")


def run(rounds=3, tokenizer=None):
    messages = list(pairs())
    stream, results = [], []
    for arm in ("frozen", "revised"):
        pairs_for_arm = [(p, n) for a, p, n in messages if a == arm]
        for method in ("full", "latest", "fields", "window"):
            start = process_time_ns()
            for iteration in range(rounds):
                cost = omitted = exact = transformed = 0
                payloads = []
                for prior, new in pairs_for_arm:
                    msg = wire(new)
                    restored = new
                    if prior and method != "full":
                        if method == "latest":
                            # The most recent result and ID, with old context carried forward.
                            item = {k: new[k] for k in ("request_id", "remaining")}
                            item["previous"] = new["previous"][-1:]
                            msg = wire(item)
                            restored = dict(prior, **item)
                            restored["previous"] = (prior["previous"] + item["previous"])[-4:]
                            omitted += len({k for k in prior.keys() | new.keys()
                                            if k not in restored or k not in new or wire(restored[k]) != wire(new[k])})
                        else:
                            patch = changes(prior, new, history=method == "window")
                            if len(candidate := wire(patch)) < len(msg):
                                restored = expand(prior, json.loads(candidate))
                                transformed += 1
                                msg = candidate
                    payloads.append(msg)
                    cost += len(msg)
                    exact += wire(restored) == wire(new)
            elapsed = (process_time_ns() - start) / rounds
            if method != "latest" and exact != len(pairs_for_arm):
                raise ValueError("Message lost information")
            stream.extend(payloads)
            results.append(dict(arm=arm, method=method, sends=len(pairs_for_arm), exact=exact, bytes=cost,
                                changed_or_lost=omitted, transformed=transformed, cpu_ns=round(elapsed)))
    if tokenizer:
        output = subprocess.check_output(tokenizer, input=b"\n".join(stream) + b"\n")
        sizes = list(map(int, output.splitlines()))
        if len(sizes) != len(stream) or min(sizes) <= 0:
            raise ValueError("Tokenizer must return one positive count per packet")
        for r in results:
            r["tokens"] = sum(sizes[:r["sends"]])
            del sizes[:r["sends"]]
    for r in results:
        print(json.dumps(r))
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tokenizer", nargs=3, metavar=("EXE", "LIB", "GGUF"))
    parser.add_argument("--check", action="store_true", help="Compare all stable counts with the saved run")
    args = parser.parse_args()
    results = run(tokenizer=args.tokenizer)
    if args.check:
        saved = Path(__file__).with_name("measurements.jsonl").read_text().splitlines()
        for old, fresh in zip(saved, results, strict=True):
            reference = json.loads(old)
            if any(reference[key] != value for key, value in fresh.items() if key != "cpu_ns"):
                raise ValueError("Changed update results")
