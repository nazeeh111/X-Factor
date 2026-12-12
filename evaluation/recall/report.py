"""Report each pass of the original recall test. Only fresh replay costs may differ."""
import argparse
import gzip
import json
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE / "initial.json.gz"
ARMS = ("record", "group", "specific", "guarded")


def load(folder, mode, variant):
    file = folder / f"{mode}-{variant}.json"
    saved = json.loads(file.read_bytes())
    times = []
    for path in sorted(folder.glob(f"cost-*-{variant}.json")):
        if mode != "project" and path.name.startswith("cost-0-") != (mode == "sealed"):
            continue
        times.append(json.loads(path.read_bytes()))
    if not times or any(len(t["samples_ns"]) != len(saved["rows"]) for t in times):
        raise ValueError(f"Incomplete costs in {file}")
    return dict(grades=saved, times=times)


def capture(paths):
    originals, scoped, repair = paths
    result = {}
    for mode in ("sealed", "adapted", "project"):
        folder = scoped if mode == "project" else originals
        for name in ARMS:
            result[f"{mode}-{name}"] = load(folder, mode, name)
    result["project-candidate"] = load(repair, "project", "candidate")
    return result


def verify(results, candidate):
    for name, data in candidate.items():
        if results[name]["grades"] != data["grades"]:
            raise ValueError(f"Different observation in {name}")
    print("Exact agreement on all grades, positions, flags and normalized byte counts.")


def show(data):
    print("pass  first  any  complete  references  empty  stable-first  changes  bytes  CPU-ms  wall-ms  setup+replay-s")
    for label, trial in data.items():
        ranks = trial["grades"]
        times = trial["times"]
        forward = ranks["by_order"]["forward"]
        samples = [x for t in times for x in t["samples_ns"]]
        print(label, forward["first"], forward["any_three"], forward["all_three"], forward["found"],
              forward["correct_empty"], ranks["stable"]["first"], ranks["stable"]["changed_order"],
              forward["bytes"], *(round(median(x[i] for x in samples) / 1e6, 3) for i in (1, 0)),
              round(sum(t["replay_wall_s"] for t in times), 1), forward["flags_by_packet"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, help="Save a new archive")
    parser.add_argument("--check", type=Path, help="Compare one newly measured project pass")
    parser.add_argument("folders", nargs="*", type=Path, help="Initial, scoped and development runs")
    args = parser.parse_args()
    if args.folders:
        result = capture(args.folders)
        if args.record:
            with args.record.open("xb") as fp:
                fp.write(gzip.compress(json.dumps(result, separators=(",", ":")).encode(), mtime=0))
        else:
            verify(json.loads(gzip.decompress(ARCHIVE.read_bytes())), result)
    else:
        result = json.loads(gzip.decompress(ARCHIVE.read_bytes()))
    if args.check:
        verify(result, {f"project-{k}": load(args.check, "project", k) for k in ARMS})
    show(result)
