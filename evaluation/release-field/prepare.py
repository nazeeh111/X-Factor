"""Recreate a trial desk from local or publicly reachable, tree-identical revisions."""

import argparse
import subprocess

from handoff import relocate
from stage import HERE, REVISIONS, stage

CANDIDATE_TREE = "dddecc340e508458557993a2e089cc5511722d1a"
PUBLIC = "86fd6b23fc96a0cde69aab7386b7ab9ad807fe15"


def resolve_candidate():
    for rev in (REVISIONS["P86"], PUBLIC):
        probe = subprocess.run(
            ["git", "rev-parse", "--verify", f"{rev}^{{tree}}"],
            cwd=HERE,
            text=True,
            capture_output=True,
            check=False,
        )
        if probe.returncode == 0 and probe.stdout.strip() == CANDIDATE_TREE:
            return rev
    raise SystemExit(
        "Fetch the public release commit named in PROTOCOL.md to reconstruct the candidate."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("label", choices=REVISIONS)
    parser.add_argument("phase", type=int, choices=(1, 2))
    args = parser.parse_args()
    if args.label == "P86":
        REVISIONS["P86"] = resolve_candidate()
    stage(args.label, args.phase)
    if args.phase == 2:
        relocate(args.label)
