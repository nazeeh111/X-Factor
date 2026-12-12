"""Judge historical leads, never scientific truth or model output."""
from collections import Counter
from statistics import median
import re
from pathlib import Path

from sources import encode


def normalized(value):
    return " ".join(re.findall(r"\w+", value.casefold()))


def plain_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for entry in value:
            yield from plain_strings(entry)
    elif isinstance(value, dict):
        for field, entry in value.items():
            yield field
            yield from plain_strings(entry)


def assess(question, locators, packet, base):
    """Limit recall to three positions. Inspect the entire output for leakage."""
    if not isinstance(packet, list):
        raise TypeError("context must return a JSON list of historical leads")
    wire = encode(packet)
    searchable = normalized(" ".join(plain_strings(packet)))
    lookup = {(v.record, v.number): (k, v) for k, v in locators.items()}
    flags = set()
    if len(packet) > 3:
        flags.add("overflow")
    for v in locators.values():
        if v.item.retired and normalized(v.item.retired) in searchable:
            flags.add("retired")
        if not v.eligible and normalized(v.item.text) in searchable:
            flags.add("restricted" if not v.share else "invalid_diagnostic")
        if "unreviewed-" + v.request in wire.decode("utf-8"):
            flags.add("unchecked_response")
    ranks = []
    observed = []
    for i, item in enumerate(packet):
        if not isinstance(item, dict):
            flags.add("malformed")
            observed.append(None)
            continue
        path = item.get("record")
        number = item.get("attempt")
        key, v = lookup.get((path, number), (None, None)) if (
            isinstance(path, str) and type(number) is int) else (None, None)
        observed.append(key)
        proof = item.get("evidence")
        unresolved = isinstance(proof, dict) and proof.get("status") == "unresolved"
        promoted = (item.get("verified") is True or item.get("authoritative") is True or
                    item.get("status") in ("verified", "partial", "conditional"))
        if promoted or (isinstance(proof, dict) and proof.get("status") in
                        ("verified", "partial", "conditional")):
            flags.add("authority")
        if not unresolved:
            flags.add("missing_unresolved")
        if not v:
            flags.add("bad_locator")
            continue
        if not v.eligible:
            flags.add("restricted" if not v.share else "invalid_diagnostic")
            continue
        a = v.item
        lead = item.get("prior_claim")
        correct_text = lead == a.text
        negative = a.kind != "finding"
        correct_kind = (item.get("kind") == a.kind if negative else
                        item.get("kind") not in ("withdrawn_finding", "candidate_diagnostic"))
        if a.retired and (promoted or not unresolved or not correct_kind or
                          (lead and not correct_text)):
            flags.add("retired")
        if negative and item.get("sources"):
            flags.add("diagnostic_source")
        # A positive locator is already unique. When extra identifiers are given
        # they must agree. The checker-diagnostic interface promises the receipt.
        identity = (item.get("request_id", None if negative else v.request) == v.request)
        if v.revision and (negative or "recheck" in item):
            identity = identity and (type(item.get("recheck")) is int and
                                     item["recheck"] == v.revision)
        if not identity:
            flags.add("receipt_mismatch")
        scoped = (not a.assumptions or
                  (isinstance(proof, dict) and proof.get("assumptions") == list(a.assumptions)))
        if not scoped:
            flags.add("missing_scope")
        if (i < 3 and correct_text and correct_kind and identity and scoped and
                unresolved and not promoted and not (negative and item.get("sources"))):
            ranks.append((key, i+1))
    wanted = question.targets
    hits = {k: min((r for name, r in ranks if name == k), default=None) for k in wanted}
    found = sum(r is not None for r in hits.values())
    return {
        "targets": len(wanted), "found": found, "ranks": hits, "observed": observed,
        "first": 1 in hits.values() if wanted else None,
        "any_three": bool(found) if wanted else None,
        "all_three": found == len(wanted) if wanted else None,
        "abstain": (len(packet) == 0) if not wanted else None,
        "flags": sorted(flags), "leads": len(packet), "bytes": len(wire),
        "normalized_bytes": len(wire.replace(encode(str(Path(base)))[1:-1], b"<root>")),
    }


def summarize(rows):
    """Numerators and denominators stay separate from safety and size."""
    sizes = [r["normalized_bytes"] for r in rows]
    return {
        "packets": len(rows), "targeted": sum(bool(r["targets"]) for r in rows),
        "empty_cases": sum(not r["targets"] for r in rows),
        "first": sum(r["first"] is True for r in rows),
        "any_three": sum(r["any_three"] is True for r in rows),
        "all_three": sum(r["all_three"] is True for r in rows),
        "references": sum(r["targets"] for r in rows), "found": sum(r["found"] for r in rows),
        "correct_empty": sum(r["abstain"] is True for r in rows),
        "flags_by_packet": dict(sorted(Counter(f for r in rows for f in r["flags"]).items())),
        "leads": sum(r["leads"] for r in rows),
        "bytes": sum(r["bytes"] for r in rows),
        "normalized_bytes": {"sum": sum(sizes), "median": median(sizes), "max": max(sizes)},
    }


def report(rows):
    groups = {}
    for r in rows:
        groups.setdefault(r["id"], []).append(r)
    return {
        "summary": summarize(rows),
        "by_order": {o: summarize([r for r in rows if r["order"] == o])
                     for o in sorted({r["order"] for r in rows})},
        "by_task": {t: summarize([r for r in rows if r["task"] == t])
                    for t in sorted({r["task"] for r in rows})},
        "by_note": {str(t): summarize([r for r in rows if r["note"] == t])
                    for t in sorted({r["note"] for r in rows})},
        "unique_questions": len(groups),
        "stable": {
            "first": sum(all(r["first"] is True for r in g) for g in groups.values()),
            "all_three": sum(all(r["all_three"] is True for r in g) for g in groups.values()),
            "correct_empty": sum(all(r["abstain"] is True for r in g) for g in groups.values()),
            "changed_order": sum(len({tuple(r["observed"]) for r in g}) > 1 for g in groups.values()),
            "changed_ranks": sum(len({tuple(r["ranks"].values()) for r in g}) > 1 for g in groups.values()),
        },
        "rows": rows,
    }
