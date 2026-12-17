"""Check one submitted quantity from its own observations and exact parent claims."""
import json
from pathlib import Path
import sys


def statement(field, row, value):
    return json.dumps([field, row["id"], row["question"], value],
                      ensure_ascii=False, separators=(",", ":"))


def verify(packet, model, read, answer):
    def reject(why):
        return dict(status="unresolved", detail=why)

    if packet.get("objective") != model["objective"]:
        return reject("Unexpected objective")
    proposal = packet["response"]
    cert = proposal.get("certificate", {})
    if not isinstance(cert, dict) or set(cert) != {"node", "value", "evidence_group"}:
        return reject("Supply an identifier, a value and a registered group")
    field = model["field"]
    nodes = {n["id"]: n for n in model["nodes"]}
    name = cert["node"]
    if not isinstance(name, str) or name not in nodes or type(cert["value"]) is not int:
        return reject("Unknown node or non-integer answer")
    node = nodes[name]
    if cert["evidence_group"] != (node["group"] or "_definition"):
        return reject("Unexpected observations")
    if proposal.get("claim") != statement(field, node, cert["value"]):
        return reject("Wrong target or claim")
    bound = proposal.get("depends_on", [])
    checked = packet.get("premises", {})
    if (type(bound) is not list or any(type(i) is not int or i < 1 for i in bound)
            or len(bound) != len(node["parents"]) or len(set(bound)) != len(bound)
            or not isinstance(checked, dict) or set(checked) != set(map(str, bound))):
        return reject("Incorrect premise list")
    parents = {}
    for verdict in checked.values():
        if not isinstance(verdict, dict) or verdict.get("status") != "partial":
            return reject("Unsupported premise")
        text = verdict.get("verified_claim")
        try:
            domain, ref, _, value = json.loads(text)
        except (ValueError, TypeError):
            return reject("Malformed premise")
        if (domain != field or ref not in node["parents"] or ref in parents
                or type(value) is not int or text != statement(field, nodes[ref], value)):
            return reject("Mismatched premise or units")
        parents[ref] = value
    group = read(node["group"]) if node["group"] else None
    expected = answer(field, name, group, {k: parents[k] for k in node["parents"]})
    if type(expected) is not int or cert["value"] != expected:
        return reject("Quantity does not follow under the current observations and premises")
    return dict(status="partial", verified_claim=statement(field, node, expected),
                detail="Independent computation for this node using only its registered inputs and premises.")


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from independent import answer

    def read(name):
        return json.loads((Path("observations") / (name + ".json")).read_bytes())

    print(json.dumps(verify(json.load(sys.stdin), json.loads(Path("graph.json").read_bytes()), read, answer)))
