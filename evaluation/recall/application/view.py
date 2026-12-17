"""Prepare the second reader's evidence without opening the author's key."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
FILES = ("README.md", "catalogue.json", "controls.py", "oracle.py")
SOURCE_FIELDS = {"status", "verified_claim", "detail", "assumptions"}
SEED = "x-factor/application/second-reader/1"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def distinct(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate field")
    return result


def decode(raw):
    def nonfinite(_):
        raise ValueError("Invalid constant")
    return json.loads(raw, object_pairs_hook=distinct, parse_constant=nonfinite)


def pretty(obj):
    return json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def digest(data):
    return sha256(data).hexdigest()


def load(source=HERE / "cases"):
    names = {p.name for p in source.iterdir()}
    require(names == {*FILES, "SHA256SUMS"}, "Unexpected files in sealed bank")
    require(all((source / n).is_file() and not (source / n).is_symlink() for n in names),
            "Expected ordinary files")
    manifest = (source / "SHA256SUMS").read_bytes()
    require((HERE / "commitment.sha256").read_text() == digest(manifest) + "  cases/SHA256SUMS\n",
            "Author commitment mismatch")
    raw = {name: (source / name).read_bytes() for name in FILES}
    require(manifest == "".join(digest(data) + "  " + name + "\n" for name, data in raw.items()).encode(),
            "Sealed source differs")
    return decode(raw["catalogue.json"])


def evidence(title, check, revised):
    require(set(check) <= SOURCE_FIELDS, "Unexpected evidence field")
    status = check["status"]
    require(status in ("partial", "conditional", "unresolved"), "Unknown status")
    item = {"title": title, "status": status, "reassessed": revised}
    if status == "unresolved":
        item["diagnostic"] = check["detail"]
    else:
        item["claim"] = check["verified_claim"]
        if status == "conditional":
            item.update(detail=check["detail"], assumptions=check["assumptions"])
    return item


def shared(data):
    questions = {q["id"]: {k: q[k] for k in ("objective", "note") if k in q}
                 for q in data["questions"]}
    records = {}
    for run in data["runs"]:
        if run["share"] is not True:
            continue
        for row in run["attempts"]:
            records[row["id"]] = evidence(run["objective"], row.get("updated", row["check"]), "updated" in row)
    require(len(records) == 80 and len(questions) == 64, "Wrong public dimensions")
    return questions, records


def aliases(items, seed, letter):
    # Separate permutations for questions and evidence. Order depends on neither
    # the answer nor the number or sequence of private records.
    def key(name):
        return digest(f"{seed}/{letter}/{name}".encode())
    order = sorted(items, key=key)
    return {name: f"{letter}{index:02d}" for index, name in enumerate(order, 1)}


def blinded(data):
    questions, records = shared(data)
    maps, public = {}, {}
    for name, items, prefix in (("questions", questions, "Q"), ("records", records, "R")):
        mapping = aliases(items, SEED, prefix)
        public[name] = {alias: items[original] for original, alias in mapping.items()}
        maps[name] = mapping
    return public, maps


def packet(source, output):
    data = load(source)
    require(set(data) == {"runs", "questions"}, "Bad catalogue layout")
    ids = [r["id"] for r in data["runs"]] + [a["id"] for r in data["runs"] for a in r["attempts"]]
    ids.extend(q["id"] for q in data["questions"])
    require(len(ids) == len(set(ids)) == 184 and all(re.fullmatch("[a-z0-9]+", i) for i in ids),
            "Invalid or colliding labels")
    public, _ = blinded(data)
    redacted = dict(runs=[r for r in data["runs"] if r["share"] is True],
                    questions=[{k: q[k] for k in ("id", "objective", "note") if k in q}
                               for q in reversed(data["questions"])])
    require(blinded(redacted) == blinded(data), "Private material affected the public packet")
    encoded = pretty(public)
    require(all(not re.search(r"\b" + label + r"\b", encoded) for label in ids), "ID in public content")
    with output.open("x", encoding="utf-8") as f:
        f.write(encoded)
    print("Sealed source and 64 questions, 80 public records checked.", digest(encoded.encode()))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    packet(args.source, args.output)
