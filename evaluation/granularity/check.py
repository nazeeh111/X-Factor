"""Verify a group of exact quantities, checking every incoming premise and internal result."""
import json
from pathlib import Path
import sys


def statement(field, key, members, values):
    items = [[n["id"], n["question"], values[n["id"]]] for n in members]
    return json.dumps([field, key, items], ensure_ascii=False, separators=(",", ":"))


def values_from(text, field, nodes, blocks):
    """Only the exact statements of eligible preceding groups supply premises."""
    try:
        domain, key, items = json.loads(text)
        result = {name:value for name, _, value in items}
        rows = [nodes[n] for n in blocks[key]["members"]]
        if (domain == field and all(type(v) is int for v in result.values()) and
                text == statement(field, key, rows, result)):
            return key, result
    except (KeyError, TypeError, ValueError, RecursionError):
        pass
    raise ValueError("Malformed claim")


def verify(packet, graph, read, answer):
    def reject(reason):
        return dict(status="unresolved", detail=reason)

    if packet.get("objective") != graph["objective"]:
        return reject("Different objective")
    field, blocks = graph["field"], graph["blocks"]
    nodes = {n["id"]:n for n in graph["nodes"]}
    reply = packet["response"]
    cert = reply.get("certificate")
    if not isinstance(cert, dict) or set(cert) != {"evidence_group", "values"}:
        return reject("Expected exactly one set of quantities")
    key, values = cert["evidence_group"], cert["values"]
    if not isinstance(key, str) or key not in blocks:
        return reject("Unknown group")
    block = blocks[key]
    rows = [nodes[n] for n in block["members"]]
    if (not isinstance(values, dict) or set(values) != set(block["members"]) or
            any(type(v) is not int for v in values.values()) or
            reply.get("claim") != statement(field, key, rows, values)):
        return reject("Wrong quantity, statement or units")
    prior = packet.get("premises", {})
    refs = reply.get("depends_on", [])
    if (not isinstance(prior, dict) or not isinstance(refs, list) or
            any(type(n) is not int or n < 1 for n in refs) or
            len(refs) != len(prior) or set(prior) != set(map(str, refs))):
        return reject("Wrong premise references")
    known, seen = {}, set()
    for premise in prior.values():
        if not isinstance(premise, dict) or premise.get("status") != "partial":
            return reject("Unconfirmed premise")
        try:
            name, data = values_from(premise.get("verified_claim"), field, nodes, blocks)
        except ValueError:
            return reject("Malformed premise")
        if name in seen or name not in block["parents"]:
            return reject("Wrong premise group")
        seen.add(name)
        known.update(data)
    if seen != set(block["parents"]):
        return reject("Missing premise group")
    observations = {k:read(k) for k in block["sources"]}
    for node in rows:
        name = node["id"]
        expected = answer(field, name, observations.get(node["group"]),
                          {p:known[p] for p in node["parents"]})
        if type(expected) is not int or expected != values[name]:
            return reject("Disagreement on " + name)
        known[name] = expected
    return dict(status="partial", verified_claim=reply["claim"],
                detail="Every submitted quantity matches the independent calculation.")


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from independent import answer
    graph = json.loads(Path("graph.json").read_bytes())
    def read(name):
        return json.loads((Path("observations")/(name+".json")).read_bytes())
    print(json.dumps(verify(json.load(sys.stdin), graph, read, answer)))
