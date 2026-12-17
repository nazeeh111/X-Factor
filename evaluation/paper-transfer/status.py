"""Inventory the frozen trial by file presence only. Never read an answer or key."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import bench


def inventory(store, schedule):
    """Observe a stopped controller between sessions. An entry is not a verified grade."""
    groups = {key: [] for key in ("closed", "started", "staged", "unused", "inspect")}
    for index, row in enumerate(schedule):
        desk = store/"desks"/row["id"]
        folder = store/"receipts"/row["id"]
        files = (desk, folder, folder/"receipt.json", folder/"partial.json",
                 desk/"START", desk/"clock.json")
        outcome = "inspect"
        if not any(p.is_symlink() for p in files):
            if not desk.exists() and not folder.exists():
                outcome = "unused"
            elif desk.is_dir() and folder.is_dir() and (folder/"partial.json").is_file():
                if (folder/"receipt.json").is_file():
                    outcome = "closed"
                elif not (folder/"receipt.json").exists():
                    if (desk/"START").is_file():
                        outcome = "started"
                    elif not (desk/"START").exists() and not (desk/"clock.json").exists():
                        outcome = "staged"
        groups[outcome].append(index)
    return groups


def controls():
    with TemporaryDirectory() as tmp:
        store = Path(tmp)
        rows = [{"id": str(n)} for n in range(7)]
        for i in range(6):
            desk = store/"desks"/str(i)
            folder = store/"receipts"/str(i)
            desk.mkdir(parents=True)
            folder.mkdir(parents=True)
            if i != 4:
                (folder/"partial.json").write_bytes(b"not JSON")
            if i == 0:
                (folder/"receipt.json").write_bytes(b"not JSON")
            if i == 1:
                (desk/"START").touch()
            if i == 2:
                (desk/"clock.json").touch()
            if i == 5:
                (folder/"receipt.json").symlink_to("partial.json")
        actual = inventory(store, rows)
        if actual != dict(closed=[0], started=[1], staged=[3], unused=[6], inspect=[2,4,5]):
            raise ValueError(actual)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--store", type=Path)
    mode.add_argument("--test", action="store_true")
    args = parser.parse_args()
    schedule = bench.verified()["schedule"]
    if args.test:
        controls()
        print("Controller inventory controls passed")
    else:
        if not all((args.store / k).is_dir() for k in ("desks", "receipts")):
            parser.error("Expected existing desks and receipts directories")
        print(json.dumps(inventory(args.store, schedule), sort_keys=True))
