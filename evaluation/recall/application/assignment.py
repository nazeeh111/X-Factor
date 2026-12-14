"""Build the session schedule from opaque keys and strata only."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import json
import sys

METHODS = ("direct", "frozen", "automatic", "browse", "somem", "automem")
SEED = sha256(Path(__file__).with_name("protocol.md").read_bytes()).digest()


def shuffle(items, label):
    def key(item):
        raw = json.dumps([label, item], ensure_ascii=False, separators=(",", ":")).encode()
        return sha256(SEED + raw).digest()
    return sorted(items, key=key)


def assign(groups):
    domains = defaultdict(list)
    for ref, field in groups.items():
        domains[field].append(ref)
    if len(domains) != 4 or set(map(len, domains.values())) != {16}:
        raise ValueError("Expected four strata of sixteen questions")
    bins = [[] for _ in range(8)]
    for field, group in domains.items():
        for i, ref in enumerate(shuffle(group, "groups")):
            bins[i//2].append(ref)
    sessions = [shuffle(items, "within") for items in bins]
    slots = shuffle([(s, method) for s in range(8) for method in METHODS], "slots")
    schedule = []
    for block in (0, 1):
        for s, method in (reversed(slots) if block else slots):
            schedule.append(dict(block=block, session=s, method=method,
                                 questions=sessions[s][::-1] if block else sessions[s]))
    return schedule


if __name__ == "__main__":
    print(json.dumps(assign(json.load(sys.stdin)), sort_keys=True, separators=(",", ":")))
