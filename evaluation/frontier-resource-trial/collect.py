"""Export every eligible witness, final scientific code and a private-state hash."""

import hashlib
import json
import shutil

from replay import CASES, HERE, digest, load, summarize


def portable(source, dest, record, derivatives):
    raw = source.read_bytes()
    sanitized = raw.replace(str(HERE.parents[1]).encode(), b"<checkout>")
    if source.name == "breakout.cpp":
        sanitized = b"\n".join(line if line.strip() else b"" for line in sanitized.split(b"\n"))
    if b"/Users/" in sanitized or b"/.codex/visualizations/" in sanitized:
        raise ValueError("Unexpected private path in participant record")
    if raw != sanitized:
        derivatives[dest.relative_to(record).as_posix()] = dict(
            sealed_sha256=hashlib.sha256(raw).hexdigest(),
            published_sha256=hashlib.sha256(sanitized).hexdigest(),
        )
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(sanitized)


def collect(label):
    desk = HERE / ".work" / label
    record = HERE / "records" / label
    checkpoints = record / "checkpoints"
    checkpoints.mkdir(parents=True, exist_ok=True)
    history = sorted((p.parent for p in (desk / "receipts").glob("*/receipt.json")), key=lambda p: int(p.name))
    for number, sealed in enumerate(history, 1):
        target = checkpoints / f"{number:03d}"
        target.mkdir(exist_ok=True)
        for filename in ("receipt.json", "answer.json"):
            shutil.copy2(sealed / filename, target / filename)
    if not history:
        return
    best = max(history, key=lambda p: (load(p / "receipt.json")["score"], int(p.name)))
    derivatives = {}
    native = {}
    snapshots = {"source": history[-1]}
    if best != history[-1]:
        snapshots["best-seal"] = best
    for role, snapshot in snapshots.items():
        states = {
            p.parent.relative_to(snapshot): p
            for p in snapshot.rglob("state.json")
            if {"objective", "history", "status"}.issubset(load(p))
        }
        for path, file in states.items():
            state = load(file)
            checks = []
            for row in state.get("history", ()):
                check = row.get("check") or {}
                checks.append({field: check[field] for field in ("status", "verified_claim", "verifier_scope")
                               if field in check})
            native[f"{role}/{path}"] = dict(sealed_sha256=digest(file), status=state["status"], checks=checks)
        for source in sorted(snapshot.rglob("*")):
            if not source.is_file():
                continue
            name = source.relative_to(snapshot)
            if any(parent in states for parent in name.parents):
                continue
            if name.name in {"answer.json", "receipt.json"}:
                continue
            portable(source, record / role / name, record, derivatives)
    if native:
        (record / "native.json").write_text(json.dumps(native, indent=2) + "\n")
    if derivatives:
        (record / "publication.json").write_text(json.dumps(derivatives, indent=2) + "\n")


if __name__ == "__main__":
    for entry in CASES:
        collect(entry)
    (HERE / "results.json").write_text(json.dumps(summarize(), indent=2) + "\n")
