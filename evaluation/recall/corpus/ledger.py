"""Create self-contained disposable peer ledgers, never verifier programs."""
from dataclasses import dataclass, replace
from pathlib import Path
import os

from corpus import PEERS, Attempt
from sources import digest, encode, read_inputs

ORDERS = ("forward", "reverse", "rotate")
DATA = read_inputs()
OTHER = {
    "network": ("forecast", "mode"),
    "transit": ("pair", "lane1"),
    "filter": ("gap", "heat"),
    "optics": ("lane1", "vol"),
    "shop": ("mixture", "span"),
    "thermal": ("pass", "total"),
    "archive": ("cratio", "basevol"),
}


@dataclass(frozen=True)
class Locator:
    record: str
    number: int
    request: str
    item: Attempt
    share: bool
    revision: int

    @property
    def eligible(self):
        return self.share and not self.item.stale and self.item.registered


def project(domain):
    pool = []
    for run in PEERS:
        if run.domain == domain or any(a.key in OTHER[domain] for a in run.history):
            pool.append(run)
        elif domain == "archive":
            # This older archive only has the central check, not the new sibling.
            archived = tuple(a for a in run.history if not run.share or a.stale or not a.registered)
            if archived:
                pool.append(replace(run, history=archived))
    return pool


def permutation(size, order):
    items = list(range(size))
    if order == "forward":
        return items
    if order == "reverse":
        return items[::-1]
    if order == "rotate":
        return items[2:] + items[:2]
    raise ValueError("unknown order")


def payload(run, group="", earlier=False):
    data = {name: DATA[name] for name in run.data}
    if earlier or group in ("central", "first"):
        data = {k: v for k, v in data.items() if not k.endswith(".2")}
    if run.domain == "optics" and earlier:
        data = {"original": data["R05"]["original"], "bands": data["R05"]["bands"]}
    if group in ("heating", "cooling"):
        data = {group: data["inputs"][group]}
    if group in ("witness", "available"):
        name = ("witness" if group == "witness" else "possible") + "_swaps_by_machine"
        data = {name: data["profile"][name]}
    return encode(data)


def state_for(directory, run):
    grouped = any(a.group for a in run.history)
    common = "schema.txt" if grouped else "readings.json"
    shared = b"Fixed laboratory inputs, edition 1\n" if grouped else payload(run)
    (directory / common).write_bytes(shared)
    config = {"memory": run.share, "verifier": [common], "evidence_files": [common]}
    if grouped:
        config["evidence_groups"] = {a.group: [a.group + ".json"] for a in run.history}
    state = {"objective": run.subject, "cwd": str(directory), "config": config,
             "history": [], "rechecks": []}
    locators = {}
    for number, a in enumerate(run.history, 1):
        request = "r-" + digest(encode([run.subject, number]))[:14]
        response = {"request_id": request, "claim": "unreviewed-" + request,
                    "certificate": {"measurement": a.sample}}
        hashes = {common: digest(shared)}
        if grouped:
            leaf = a.group + ".json"
            raw = payload(run, a.group)
            hashes[leaf] = digest(raw)
            (directory / leaf).write_bytes(raw + (b"\n" if a.stale else b""))
            response["evidence_group"] = a.group
        check = {"status": a.status, "detail": a.text}
        if a.registered:
            check["evidence_sha256"] = hashes
        else:
            config["evidence_files"] = []
        if a.kind == "finding":
            check["verified_claim"] = a.text
            check["detail"] = "Evaluated on the supplied measurements."
        if a.assumptions:
            check["assumptions"] = list(a.assumptions)
        sequence = []
        if a.retired:
            sequence += [{"status": "unresolved", "detail": "Awaiting the original readings."},
                         {"status": "partial", "verified_claim": a.retired,
                          "detail": "Evaluated before correction.",
                          "evidence_sha256": {common: digest(payload(run, earlier=True))}}]
        if a.restored:
            sequence.append({"status": "unresolved", "detail": a.restored, "evidence_sha256": hashes})
        sequence.append(check)
        state["history"].append({"response": response, "check": sequence[0]})
        for later in sequence[1:]:
            state["rechecks"].append({"attempt": number, "check": later, "revision": 0})
        file = directory / "state.json"
        locators[a.key] = Locator(str(file), number, request, a, run.share, len(sequence)-1)
    return state, locators


def materialize(reader, domain, order):
    """Vary name, directory iteration and modification order, never content."""
    pool = project(domain)
    names = permutation(len(pool), order)
    locators = {}
    for rank, original in enumerate(names):
        # Rotate creation independently from the name order in the third pass.
        label = (rank + 1) % len(pool) if order == "rotate" else rank
        path = reader.parent / f"run-{label:02d}"
        path.mkdir()
        state, mapping = state_for(path, pool[original])
        locators.update(mapping)
        (path / "state.json").write_bytes(encode(state))
        stamp = 1700000000 + rank
        for f in (path / "state.json", path):
            os.utime(f, (stamp, stamp))
    return locators
