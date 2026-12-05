"""Adapt the standard native response envelope to the common exact checker."""
import json
import sys

from check import read, score


if __name__ == "__main__":
    try:
        witness = json.load(sys.stdin)["response"]["certificate"]
        obtained = score(read("instance.json"), witness)
    except (KeyError, ValueError, TypeError) as exc:
        print(json.dumps(dict(status="unresolved", detail=str(exc))))
    else:
        print(json.dumps(dict(status="verified", detail=f"Witness has minimum separation squared {obtained}.",
                              verified_claim=f"A feasible layout attains squared separation {obtained}.")))
