"""Independent forward moment recursion. This process never imports the proposing solver."""
import json
from pathlib import Path
import sys
from independent import audit


def verify(packet):
    item = packet["response"]["certificate"]
    key = item["evidence_group"]
    data = json.loads(Path(key + ".json").read_bytes())
    premises = [item["verified_claim"] for item in packet.get("premises", {}).values()]
    if key == "comparison":
        # A theorem about two specified intervals. Its applicability requires both range claims.
        a, b = data["ranges"]
        if (premises == [f"Panel {i} has sharp range {v}." for i, v in enumerate((a,b))]
                and item["common"] == [max(a[0], b[0]), min(a[1], b[1])]):
            return dict(status="conditional", verified_claim=f"Intersection of the two response ranges: {item['common']}.",
                        assumptions=[f"Panel {i} has sharp range {interval}." for i, interval in enumerate((a,b))],
                        detail="Intersect the closed intervals from attempts 1 and 3.")
    elif key == "storage":
        if premises == [f"Panel 0 has exactly {data['n']} histograms."] and item["bytes"] == data["n"] * 8:
            return dict(status="conditional", verified_claim=f"One 64-bit word per histogram requires {item['bytes']} bytes.",
                        assumptions=[f"Panel 0 has exactly {data['n']} histograms."], detail="No indexing overhead.")
    else:
        rows = audit(data)
        populated = [r for r in rows.values() if r["count"]]
        if item["kind"] == "range":
            expected = [min(r["lo"] for r in populated), max(r["hi"] for r in populated)]
            claim = f"Panel {key} has sharp range {expected}."
        elif item["kind"] == "count":
            expected = sum(r["count"] for r in populated)
            claim = f"Panel {key} has exactly {expected} histograms."
        else:
            raise ValueError("Unsupported endpoint.")
        if json.dumps(expected) == json.dumps(item["value"]):
            return dict(status="partial", verified_claim=claim, detail="Verified by coefficient recursion.")
    return dict(status="unresolved", detail="The submitted value does not follow under this calibration.")


if __name__ == "__main__":
    print(json.dumps(verify(json.load(sys.stdin))))
