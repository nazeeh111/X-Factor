"""Verify serial timing, sealed bytes and the independently graded continuation."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from score import compare

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from referee.verify import score_file


def check_relabelings(folder, center, scores):
    shells = json.loads((ROOT.parent / "neighborhood/results.json").read_bytes())["shells"]
    transforms = json.loads((ROOT / "relabelings.json").read_bytes())
    other = folder / "A/observed/5a84e690957ee80388d28985efb699143a047c4e49a8ce19d047919551d8a599.json"
    score = score_file("case-b", other)
    if (not score["valid"] or score["numerator"] != 2489807238332416
            or score["numerator"] in {row["maximum"] for row in shells}):
        raise ValueError("The additional archived-class distinction differs")
    for slot, record in transforms.items():
        witness = record["witness"]
        best = scores["slots"][slot]["best_nonlocal"]["ties"]
        if witness not in {row["sha256"] for row in best}:
            raise ValueError("Map refers to a different construction")
        path = folder / slot / "observed" / (witness + ".json")
        if not path.exists():
            path = folder / slot / "certificate.json"
        target = json.loads(path.read_bytes())["certificate"]["diagonals"]
        source = center.copy()
        for offset in shells[record["shell"]]["flipped_offsets"]:
            source[22 + offset] *= -1
        rows, cols = record["rows"], record["cols"]
        if sorted(rows) != list(range(23)) or sorted(cols) != list(range(23)):
            raise ValueError("Claimed map is not a pair of permutations")
        if any(target[22+j-i] != source[22+cols[j]-rows[i]] for i in range(23) for j in range(23)):
            raise ValueError("Matrix equality failed under the supplied permutations")


def replay():
    manifest = json.loads((ROOT / "manifest.json").read_bytes())
    for name, digest in manifest["sha256"].items():
        if sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed study artifact {name}")
    with TemporaryDirectory() as workspace:
        folder = Path(workspace)
        with ZipFile(ROOT / "snapshots.zip") as archive:
            archive.extractall(folder)
        center = ROOT.parent / "certificates/b-candidate.json"
        actual = compare(folder, center.read_bytes())
        expected = json.loads((ROOT / "results.json").read_bytes())
        check_relabelings(folder, json.loads(center.read_bytes())["certificate"]["diagonals"], actual)
        if actual != expected:
            raise ValueError("Published and recomputed blind scores differ")
        end = 0
        for receipt in manifest["windows"]:
            slot = receipt["slot"]
            if receipt["start_utc"] < end or receipt["limit_seconds"] != 360:
                raise ValueError("Windows overlap or limits differ")
            end = receipt["start_utc"] + receipt["closed_seconds"]
            timing = json.loads((folder / slot / "timing.json").read_bytes())
            if any(timing[key] != receipt[key] for key in timing):
                raise ValueError("Window and frozen timing differ")
            outcome = actual["slots"][slot]
            if outcome["issues"]:
                raise ValueError(f"Unverified candidate in {slot}")
            final = outcome["final"]
            if final and score_file("case-b", folder / slot / "certificate.json")["numerator"] != final["score"]:
                raise ValueError("Final disagrees with independent trace calculation")
            for item in outcome["best_nonlocal"]["ties"]:
                path = folder / slot / "observed" / (item["sha256"] + ".json")
                if not path.exists():
                    path = folder / slot / "certificate.json"
                if score_file("case-b", path)["numerator"] != item["score"]:
                    raise ValueError("Nonlocal witness disagrees with trace calculation")
    return actual


if __name__ == "__main__":
    results = replay()
    for slot, data in results["slots"].items():
        final = data["final"]
        print(slot, "final", final["score"] if final else None, "best nonlocal", data["best_nonlocal"]["score"])
