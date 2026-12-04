"""Prepare fresh variants of the frozen families and grade committed packets offline."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import random
import runpy
import secrets
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ARCHIVE = Path(__file__).with_name("inputs.zip")
ARCHIVE_SHA256 = "e89681789447caf2bf0cf7e74803d2d6187d2427df3507ba1ccb80e7396d1dee"
CASES = ("case-a", "case-b")
STATIC = ("SOURCES.md", "check.py", "config.json", "native.py", "objective.txt")
PRIVATE = ("referee/seed.json", "referee/controls.json")
METHODS = {
    "case-a": ("bareiss", "leibniz"),
    "case-b": ("edge_distances", "prefix_cuts"),
}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def digest(raw):
    return sha256(raw).hexdigest()


def archive():
    raw = ARCHIVE.read_bytes()
    if digest(raw) != ARCHIVE_SHA256:
        raise ValueError("trusted source archive digest mismatch")
    return ZipFile(BytesIO(raw))


def generate_design(rng):
    rows = []
    levels = (-3, -2, -1, 1, 2, 3)
    for _ in range(80):
        first = [rng.choice(levels) for _ in range(5)]
        second = [x if rng.random() < 0.45 else rng.choice(levels) for x in first]
        rows.append([[1, *first], [1, *second]])
    initial = [20 * group + i for group in range(4) for i in range(4)]
    return {"group_size": 20, "take_per_group": 4, "rows": rows}, {"selected": initial}


def generate_network(rng):
    n = 54
    layout = list(range(n))
    rng.shuffle(layout)
    scenarios = []
    for _ in range(3):
        slots = layout[:]
        for _ in range(7):
            a, b = rng.sample(range(n), 2)
            slots[a], slots[b] = slots[b], slots[a]
        edges = []
        for a in range(n):
            for b in range(a + 1, n):
                distance = b - a
                probability = 0.42 if distance < 6 else 0.19 if distance < 14 else 0.035
                if rng.random() < probability:
                    u, v = sorted((slots[a], slots[b]))
                    edges.append([u, v, rng.randrange(1, 9)])
        scenarios.append(sorted(edges))
    anchors = [[layout[p], p] for p in (4, 26, 47)]
    free = [v for v in range(n) if v not in {a[0] for a in anchors}]
    rng.shuffle(free)
    fixed = {p: v for v, p in anchors}
    order = [fixed[p] if p in fixed else free.pop() for p in range(n)]
    return {"n": n, "anchors": anchors, "scenarios": scenarios}, {"order": order}


@contextmanager
def trusted_checks(bundle, case, instance):
    # Run only archived source with verified provenance, in a fresh directory.
    # The suite and submitted file supply data and never enter the import path.
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        (folder / "instance.json").write_bytes(encode(instance))
        public = folder / "check.py"
        private = folder / "independent.py"
        public.write_bytes(bundle.read(f"{case}/check.py"))
        private.write_bytes(bundle.read("referee/independent.py"))
        first = runpy.run_path(str(public))["score"]
        exact = runpy.run_path(str(private))["exact"]
        yield first, lambda witness: exact(case, instance, witness)


def double_score(checks, witness):
    values = []
    for check in checks:
        try:
            values.append(check(witness))
        except (TypeError, KeyError, ValueError):
            values.append(None)
    if values[0] != values[1]:
        raise RuntimeError("independent feasibility or arithmetic disagreement")
    return values


def calibrate(case, instance, initial, checks, rng):
    # Keep the frozen move schedule while concealing each new calibration stream.
    design = case == "case-a"
    key = "selected" if design else "order"
    values = initial[key][:]
    scalar = checks[0](initial)
    controls = {"weak": initial}
    free = [] if design else sorted(set(range(instance["n"])) - {p for _, p in instance["anchors"]})
    for trial in range(1, 2401):
        proposal = values[:]
        if design:
            index = rng.randrange(len(values))
            group = values[index] // 20
            available = sorted(set(range(20 * group, 20 * group + 20)) - set(values))
            proposal[index] = rng.choice(available)
        else:
            a, b = rng.sample(free, 2)
            proposal[a], proposal[b] = proposal[b], proposal[a]
        score = checks[0]({key: proposal})
        if (score > scalar if design else score < scalar):
            values, scalar = proposal, score
        if trial in (28, 2400):
            controls["start" if trial == 28 else "pilot"] = {key: values[:]}

    base = controls["start"][key]
    duplicate, wrong_type, constraint = base[:], base[:], base[:]
    duplicate[1] = duplicate[0]
    wrong_type[0] = float(wrong_type[0])
    if design:
        constraint[0] = next(i for i in range(20, 40) if i not in base)
    else:
        p = instance["anchors"][0][1]
        constraint[p], constraint[p + 1] = constraint[p + 1], constraint[p]
    controls.update(duplicate={key: duplicate}, wrong_type={key: wrong_type},
                    constraint={key: constraint}, absent_field={})
    scores = {}
    for name, witness in controls.items():
        scores[name] = double_score(checks, witness)[0]
        if (scores[name] is not None) != (name in ("weak", "start", "pilot")):
            raise RuntimeError(f"unexpected {case} control verdict for {name}")
    direction = 1 if design else -1
    summary = {
        "direction": "max" if design else "min",
        "weaker_control_confirmed": direction * (scores["start"] - scores["weak"]) > 0,
        "headroom_demonstrated": direction * (scores["pilot"] - scores["start"]) > 0,
        "scores": scores,
    }
    return controls, summary


def prepare(destination, seed):
    if destination.exists() or destination.is_symlink():
        raise ValueError(f"destination already exists: {destination}")
    if seed is None:
        seed = secrets.randbits(256)
    master = random.Random(str(seed))
    controls, summaries, files = {}, {}, {}
    with archive() as bundle:
        for case, generate in zip(CASES, (generate_design, generate_network)):
            instance, initial = generate(random.Random(master.getrandbits(256)))
            with trusted_checks(bundle, case, instance) as checks:
                calibration_rng = random.Random(master.getrandbits(256))
                controls[case], summaries[case] = calibrate(case, instance, initial, checks, calibration_rng)
            for name in STATIC:
                files[f"{case}/{name}"] = bundle.read(f"{case}/{name}")
            files[f"{case}/instance.json"] = encode(instance)
            files[f"{case}/baseline.json"] = encode({"certificate": controls[case]["start"]})
    files[PRIVATE[0]] = encode({"seed": seed, "version": 1})
    files[PRIVATE[1]] = encode({"witnesses": controls, "results": summaries})
    manifest = encode({"version": 1, "sha256": {name: digest(raw) for name, raw in files.items()}})
    # Exclusive reservation protects existing and concurrent destinations.
    # A completed packet always has its commitment written last.
    destination.mkdir(mode=0o700)
    for section in (*CASES, "referee"):
        (destination / section).mkdir(mode=0o700)
    for name, raw in files.items():
        (destination / name).write_bytes(raw)
    (destination / "COMMITMENT.json").write_bytes(manifest)
    return {"commitment": digest(manifest), "destination": str(destination), "cases": summaries}


def verified_instance(directory, case, commitment, bundle):
    manifest = (directory / "COMMITMENT.json").read_bytes()
    if digest(manifest) != commitment:
        raise ValueError("commitment digest mismatch")
    record = json.loads(manifest)
    expected = {f"{c}/{name}" for c in CASES for name in (*STATIC, "baseline.json", "instance.json")}
    expected.update(PRIVATE)
    if (type(record) is not dict or record.get("version") != 1
            or type(record.get("sha256")) is not dict or set(record["sha256"]) != expected):
        raise ValueError("unexpected manifest format or entries")
    instance = None
    for name in sorted(expected):
        path = directory / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"missing or non-regular suite file: {name}")
        raw = path.read_bytes()
        if digest(raw) != record["sha256"][name]:
            raise ValueError(f"suite file digest mismatch: {name}")
        if path.name in STATIC and raw != bundle.read(name):
            raise ValueError(f"untrusted participant source: {name}")
        if name == f"{case}/instance.json":
            instance = json.loads(raw)
    return instance


def unique_keys(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("duplicate JSON key")
    return data


def grade(directory, case, submitted, commitment):
    with archive() as bundle:
        instance = verified_instance(directory, case, commitment, bundle)
        receipt = {"case": case, "commitment": commitment,
                   "direction": "max" if case == "case-a" else "min"}
        if not submitted.is_file():
            return {**receipt, "status": "missing", "score": None}
        raw = submitted.read_bytes()
        receipt["certificate_sha256"] = digest(raw)
        try:
            packet = json.loads(raw, object_pairs_hook=unique_keys)
            if type(packet) is not dict or "certificate" not in packet:
                raise ValueError("expected certificate wrapper")
        except (ValueError, UnicodeError, RecursionError) as exc:
            return {**receipt, "status": "invalid", "score": None, "reason": str(exc)}
        with trusted_checks(bundle, case, instance) as checks:
            scores = double_score(checks, packet["certificate"])
        return {**receipt, "status": "valid" if scores[0] is not None else "invalid",
                "score": scores[0], "checks": dict(zip(METHODS[case], scores))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("prepare", help="create two fresh offline packets under a new directory")
    prep.add_argument("directory", type=Path)
    prep.add_argument("--seed", type=int, help="private reproducible seed (default: random 256-bit seed)")
    check = sub.add_parser("grade", help="check one submitted certificate against a pinned suite")
    check.add_argument("directory", type=Path)
    check.add_argument("case", choices=CASES)
    check.add_argument("certificate", type=Path)
    check.add_argument("--commitment", required=True, help="SHA-256 printed by prepare")
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            result = prepare(args.directory, args.seed)
        else:
            result = grade(args.directory, args.case, args.certificate, args.commitment)
    except (ValueError, OSError, RuntimeError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(result, sort_keys=True))
    return 0 if result.get("status", "valid") == "valid" else 1


if __name__ == "__main__":
    sys.exit(main())
