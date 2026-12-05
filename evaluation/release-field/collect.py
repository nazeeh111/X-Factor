"""Collect sealed evidence without publishing host paths, binaries or private engine state."""

import argparse
import gzip
import hashlib
import io
import json
import tarfile

from stage import HERE, REVISIONS

OMIT = {
    "receipt.json",
    "cpu.jsonl",
    "REPORT.md",
    "answer.json",
    "intake.json",
    "packet.json",
    "next.json",
    "native.json",
    "review-packet.json",
}


def save_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def raw_seals(desk):
    return sorted(
        p for p in (desk / "receipts").glob("*") if (p / "receipt.json").is_file()
    )


def archive(snap, out):
    manifest = {}
    portable = {}
    for p in sorted(snap.rglob("*")):
        relative = p.relative_to(snap)
        if (
            not p.is_file()
            or p.is_symlink()
            or p.name in OMIT
            or "run" in relative.parts
        ):
            continue
        if any(part.startswith(".") for part in relative.parts):
            continue
        data = p.read_bytes()
        if b"\x00" in data:
            continue
        try:
            txt = data.decode()
        except UnicodeDecodeError:
            continue
        # Native response/packet JSON is not an input to the independent
        # solver. Retain a small versioned-state summary separately.
        if p.suffix == ".json":
            try:
                obj = json.loads(data)
            except ValueError:
                pass
            else:
                if (
                    isinstance(obj, dict)
                    and "certificate" not in obj
                    and obj.keys()
                    & {
                        "request_id",
                        "request",
                        "next_request",
                        "run_id",
                        "pending_request",
                    }
                ):
                    continue
        # Suppress absolute host names, retaining replay instructions relative
        # to each investigator's desk. Archive originals by hash for comparison.
        body = txt
        for label in REVISIONS:
            for phase in ("1", "2"):
                body = body.replace(str(HERE / ".work" / label / phase), ".")
        if "/Users/" in body:
            continue
        portable[str(relative)] = body.encode()
        manifest[str(relative)] = hashlib.sha256(data).hexdigest()
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tar:
        for name, data in portable.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mode = 0o644
            tar.addfile(info, io.BytesIO(data))
    (out / "evidence.tar.gz").write_bytes(gzip.compress(buf.getvalue(), mtime=0))
    return manifest


def collect(label, phase):
    area = HERE / ".work" / label
    desk = area / (
        "closed-1" if phase == 1 and (area / "closed-1").exists() else str(phase)
    )
    out = HERE / "records" / label / str(phase)
    out.mkdir(parents=True, exist_ok=True)
    snaps = raw_seals(desk)
    origin = json.loads((desk / ".clock.json").read_text())
    if not snaps:
        save_json(out / "trace.json", {"start_utc": origin["utc"], "seals": []})
        return
    traces = []
    for s in snaps:
        receipt = json.loads((s / "receipt.json").read_text())
        answer = s / "answer.json"
        raw = json.loads(answer.read_text())
        traces.append(
            {
                "seal": receipt,
                "answer_sha256": hashlib.sha256(answer.read_bytes()).hexdigest(),
                "submitted_pairs": len(raw["pairs"]),
                "submitted_triples": len(raw["triples"]),
                "bulletin_floor": raw.get("bulletin_floor"),
            }
        )
    selected = snaps[-1]
    manifest = archive(selected, out)
    for name in ("answer.json", "REPORT.md"):
        p = selected / name
        if p.is_file():
            body = p.read_text()
            for k in ("1", "2"):
                body = body.replace(str(area / k), ".")
            if "/Users/" in body:
                raise ValueError("host path in " + name)
            (out / name).write_text(body)
    log = desk / "cpu.jsonl"
    cpu = (
        [json.loads(line) for line in log.read_text().splitlines() if line]
        if log.exists()
        else []
    )
    cpu = [r for r in cpu if r["phase"] == phase]
    measured = {
        "commands": len(cpu),
        "user": round(sum(r["user"] for r in cpu), 4),
        "system": round(sum(r["system"] for r in cpu), 4),
        "failed_commands": sum(r["code"] != 0 for r in cpu),
    }
    native = None
    state = selected / "run" / "state.json"
    if state.exists():
        obj = json.loads(state.read_text())
        native = {
            k: obj.get(k)
            for k in ("status", "phase", "attempt", "step", "checks")
            if isinstance(obj.get(k), (str, int))
        }
        native["attempt_checks"] = [
            record.get("check", {}).get("status") for record in obj.get("history", [])
        ]
        native["supplementary_checks"] = []
        for checked in sorted((state.parent / "claim-checks").glob("*.json")):
            entry = json.loads(checked.read_text())
            result = entry.get("check", {})
            native["supplementary_checks"].append(
                {
                    "attempt": entry.get("attempt"),
                    "status": result.get("status"),
                    "scope": entry.get("scope"),
                }
            )
        native["sealed_state_sha256"] = hashlib.sha256(state.read_bytes()).hexdigest()
        native["state_collections"] = {
            k: len(obj[k])
            for k in ("attempts", "history", "findings", "requests")
            if isinstance(obj.get(k), list)
        }
    save_json(
        out / "trace.json",
        {
            "start_utc": origin["utc"],
            "seals": traces,
            "science_cpu_seconds": measured,
            "native": native,
            "archive_source_hashes": manifest,
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("label", choices=REVISIONS)
    parser.add_argument("phase", type=int, choices=(1, 2))
    args = parser.parse_args()
    collect(args.label, args.phase)
