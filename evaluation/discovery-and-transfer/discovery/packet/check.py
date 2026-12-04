"""Public feasibility checker for submitted edge sequences in the binary 9-cube."""
import argparse
import json
import sys
from pathlib import Path


def edge_length(certificate):
    transitions = certificate["transitions"]
    if not isinstance(transitions, list) or len(transitions) > 511:
        raise ValueError("expected at most 511 coordinate flips")
    prior = set()
    head = 0
    for bit in transitions:
        if type(bit) is not int or not 0 <= bit < 9:
            raise ValueError("every flip must be a coordinate in 0..8")
        nxt = head ^ (1 << bit)
        if nxt in prior or any(nxt ^ (1 << j) in prior for j in range(9)):
            raise ValueError("repeated vertex or chord")
        prior.add(head)
        head = nxt
    return len(transitions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path)
    args = parser.parse_args()
    try:
        cert = json.loads(args.file.read_text()) if args.file else json.load(sys.stdin)["response"]["certificate"]
        length = edge_length(cert)
        claim = f"A chordless path of {length} edges in the binary 9-cube."
        result = dict(status="partial", detail=claim, verified_claim=claim,
                      progress_metric=dict(name="edges", direction="max", scope="Q9 induced path", value=length))
    except (KeyError, ValueError, TypeError, OSError) as err:
        result = dict(status="unresolved", detail=str(err))
    print(json.dumps(result))
    return int(args.file is not None and result["status"] == "unresolved")


if __name__ == "__main__":
    sys.exit(main())
