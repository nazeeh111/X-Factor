"""Restore a seal into a fresh desk and relocate absolute native-state references."""

import argparse

from stage import HERE, REVISIONS, stage


def relocate(label):
    area = HERE / ".work" / label
    native = area / "2" / "run"
    old, new = str(area / "1").encode(), str(area / "2").encode()
    count = 0
    for p in native.rglob("*"):
        if p.is_file() and not p.is_symlink():
            data = p.read_bytes()
            if old in data:
                p.write_bytes(data.replace(old, new))
                count += 1
    print(f"Relocated absolute paths in {count} sealed native files.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("label", choices=REVISIONS)
    parser.add_argument("--already-staged", action="store_true")
    args = parser.parse_args()
    if not args.already_staged:
        stage(args.label, 2)
    relocate(args.label)
