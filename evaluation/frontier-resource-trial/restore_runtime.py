"""Verify the frozen experiment runtime and optionally restore it into a new directory."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

from runtime_identity import identity

HERE = Path(__file__).resolve().parent


def verified_runtime():
    files = {}
    for source in (HERE.parent / "new-field-trial" / "candidate-runtime.zip", HERE / "candidate-delta.zip"):
        with ZipFile(source) as archive:
            for item in archive.infolist():
                if item.is_dir():
                    continue
                name = Path(item.filename)
                if name.is_absolute() or ".." in name.parts or str(name) != item.filename:
                    raise ValueError("Unsafe runtime member name")
                mode = 0o755 if (item.external_attr >> 16) & 0o111 else 0o644
                files[item.filename] = archive.read(item), mode
    expected = json.loads((HERE / "runtime-identity.json").read_text())
    digests = {name: hashlib.sha256(value).hexdigest() for name, (value, _) in files.items()}
    if identity(digests) != expected["manifest_sha256"] or len(files) != expected["files"]:
        raise ValueError("Runtime differs from the investigator's staged file commitment")
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Restore into a new directory")
    dest = parser.parse_args().out
    files = verified_runtime()
    if dest:
        dest.mkdir()
        for name, (data, mode) in files.items():
            path = dest / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            path.chmod(mode)
    print(f"Matched all {len(files)} files in the frozen scientific runtime.")
