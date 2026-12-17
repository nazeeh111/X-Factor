"""Optional lossless updates for a host retaining its previous full request."""
from hashlib import sha256
import json

# Scoped leads and authority are live on every read. Always transmit their
# current value. The pending ledger deliberately omits some of these fields.
REUSABLE = frozenset({
    "objective", "instructions", "guidance", "capabilities", "research_check",
    "pathway", "recorded_attempts", "earlier", "earlier_evidence_to_revalidate",
    "reframe", "follow_up", "evidence", "evidence_groups",
})


def encode(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()


def changes(before, current, *, history=True):
    """Return the next full packet when the base is unsuitable or changes cost more."""
    if (not before or "request_id" not in current or "request_id" not in before
            or current.get("remaining") != before.get("remaining", 0) - 1
            or before.get("objective") != current.get("objective")
            or "recheck_candidate" in current):
        return current
    keep = [key for key in current if key in REUSABLE and key in before
            and encode(before[key]) == encode(current[key])]
    delta = {key: value for key, value in current.items() if key not in keep}
    retained = 0
    if history:
        old = before.get("previous", [])
        new = current.get("previous", [])
        for n in range(min(len(old), len(new) - 1), 0, -1):
            if encode(old[-n:]) == encode(new[:n]):
                retained = n
                delta["previous"] = new[n:]
                break
    raw = encode(current)
    part = dict(after=before["request_id"], keep=keep, retain_recent=retained, update=delta,
                sha256=sha256(raw).hexdigest())
    return part if len(encode(part)) < len(raw) else current


def expand(before, message):
    """Recreate a full request. On an invalid base or message, fetch a fresh 'next'."""
    if isinstance(message, dict) and "after" not in message and "update" not in message:
        return message
    try:
        if (set(message) != {"after", "keep", "retain_recent", "update", "sha256"}
                or message["after"] != before["request_id"]
                or not isinstance(message["keep"], list) or not isinstance(message["update"], dict)
                or not REUSABLE.issuperset(message["keep"])):
            raise ValueError("Wrong parent or field list")
        result = {k: before[k] for k in message["keep"]}
        result.update(message["update"])
        n = message["retain_recent"]
        if type(n) is not int or not 0 <= n <= len(before.get("previous", [])):
            raise ValueError("Wrong history window")
        if n:
            result["previous"] = before["previous"][-n:] + result["previous"]
        if ("request_id" in result and result.get("remaining") == before["remaining"] - 1
                and sha256(encode(result)).hexdigest() == message["sha256"]):
            return result
    except (TypeError, KeyError, ValueError):
        pass
    raise ValueError("Cannot reconstruct the research request. Fetch a full packet with next or --resume.")
