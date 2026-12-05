"""Archive final timely snapshots and grade eligible result histories."""

import argparse
import hashlib
import json

import oracle
from stage import ARMS, HERE, seals


def counts(grade):
    primary = []
    false = 0
    for outcome in grade.values():
        if isinstance(outcome, dict):
            primary.append(len(outcome["correct"]))
            false += len(outcome["false"])
        else:
            primary.append(int(outcome == "correct"))
            false += int(outcome == "false")
    return dict(primary=primary, false=false)


def history(desk, phase):
    result = []
    for seal in seals(desk):
        receipt = oracle.load(seal / "receipt.json")
        if receipt["phase"] != phase or receipt["elapsed"] > {1: 300, 2: 480}[phase]:
            raise ValueError(f"Invalid receipt {seal}")
        grade = oracle.grade(oracle.load(seal / "answer.json"), phase)
        fingerprints = {
            name: hashlib.sha256((seal / name).read_bytes()).hexdigest()
            for name in ("answer.json", "REPORT.md", "amendment-link.json")
            if (seal / name).is_file()
        }
        result.append(dict(receipt=receipt, sha256=fingerprints, **counts(grade)))
    return result


def grade_archive():
    result = {}
    for label in ARMS:
        result[label] = {}
        for phase in (1, 2):
            record = HERE / "records" / label / str(phase)
            answer = record / "answer.json"
            if not answer.exists():
                result[label][phase] = {"status": "no eligible snapshot"}
                continue
            grade = oracle.grade(oracle.load(answer), phase)
            log = record / "cpu.jsonl"
            cpu = []
            if log.exists():
                cpu = [json.loads(line) for line in log.read_text().splitlines()]
            elapsed = oracle.load(record / "receipt.json")["elapsed"]
            accepted = oracle.load(record / "checkpoint-history.json")
            first = next(x["receipt"]["elapsed"] for x in accepted
                         if x["primary"] == counts(grade)["primary"] and x["false"] == counts(grade)["false"])
            result[label][phase] = dict(
                grade=grade, **counts(grade), elapsed=elapsed, first_final_score=first,
                metered_cpu=round(sum(row["user"] + row["system"] for row in cpu if row["phase"] == phase), 4),
            )
    return result


CHECKOUT_MARKER = b"<checkout>"
PRIVATE_PREFIXES = (b"/Users/", b"/.codex/visualizations/")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def publish_snapshot(source, target, changed):
    raw = source.read_bytes()
    checkout = str(HERE.parents[1]).encode()
    public = raw.replace(checkout, CHECKOUT_MARKER)
    if any(prefix in public for prefix in PRIVATE_PREFIXES):
        raise ValueError("Unexpected private path in publication input")
    if raw != public:
        changed[target.relative_to(HERE / "records").as_posix()] = {
            "sealed_sha256": sha256(raw),
            "published_sha256": sha256(public),
        }
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(public)


def grab():
    changed = {}
    for label in ARMS:
        for phase in (1, 2):
            desk = HERE / ".work" / label / str(phase)
            complete = seals(desk)
            if not complete:
                continue
            record = HERE / "records" / label / str(phase)
            record.mkdir(parents=True, exist_ok=True)
            original = complete[-1]
            for source in sorted(original.rglob("*")):
                if source.is_file():
                    publish_snapshot(source, record / source.relative_to(original), changed)
            (record / "checkpoint-history.json").write_text(json.dumps(history(desk, phase), indent=2) + "\n")
            for name in ("runtime", "handoff"):
                stamp = desk / f".{name}.json"
                if stamp.exists():
                    publish_snapshot(stamp, record / f"{name}.json", changed)
    (HERE / "publication.json").write_text(json.dumps({
        "checkout_marker": CHECKOUT_MARKER.decode(),
        "normalized": dict(sorted(changed.items())),
    }, indent=2) + "\n")


def verify_publication():
    manifest = oracle.load(HERE / "publication.json")
    assert manifest["checkout_marker"] == CHECKOUT_MARKER.decode()
    normalized = manifest["normalized"]
    root = HERE / "records"
    observed = set()
    for file in sorted(root.rglob("*")):
        if not file.is_file():
            continue
        data = file.read_bytes()
        assert not any(prefix in data for prefix in PRIVATE_PREFIXES), file.relative_to(root)
        if CHECKOUT_MARKER not in data:
            continue
        key = file.relative_to(root).as_posix()
        assert sha256(data) == normalized[key]["published_sha256"], key
        observed.add(key)
    assert observed == set(normalized)
    for label in ARMS:
        for phase in (1, 2):
            record = root / label / str(phase)
            final = oracle.load(record / "checkpoint-history.json")[-1]
            for name, sealed in final["sha256"].items():
                key = f"{label}/{phase}/{name}"
                file = record / name
                reference = normalized[key]["sealed_sha256"] if key in normalized else sha256(file.read_bytes())
                assert reference == sealed, key


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--archive", action="store_true")
    args = cli.parse_args()
    if args.archive:
        grab()
    print(json.dumps(grade_archive(), indent=2))
