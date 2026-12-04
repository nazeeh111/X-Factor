import json
import sys

sys.dont_write_bytecode = True
from checker import evaluate


def main():
    try:
        packet = json.load(sys.stdin)
        result = evaluate({"certificate": packet["response"]["certificate"]})
        verdict = {"status": "partial", "detail": f"Exact {result['metric']}: {result['score']}.",
                   "verified_claim": result["verified_claim"]}
    except (ValueError, TypeError, KeyError) as exc:
        verdict = {"status": "unresolved", "detail": str(exc)}
    print(json.dumps(verdict))


if __name__ == "__main__":
    main()
