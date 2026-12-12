"""Replay the registered four-way comparison. Requires Git history and Python 3.10+."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter, perf_counter_ns, process_time_ns

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PIN = json.loads((HERE / "pins.json").read_bytes())
GUARDED = "19b0baa2542575a1539aa061892de584518af0cc"
ENGINES = tuple(PIN["engines"])
RUNTIME = ("research", "xfactor.py", "research_policy.py", "integrations", "catalog", "docs",
           ".agents/skills/x-factor", "CLI.md")
# Each treatment occurs once per position and follows every other one exactly once.
SEQUENCE = ((0, 1, 3, 2), (1, 2, 0, 3), (2, 3, 1, 0), (3, 0, 2, 1))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def validate():
    for base, manifest in ((HERE, "holdout.sha256"), (HERE / "corpus", "SHA256SUMS")):
        for row in (base / manifest).read_text().splitlines():
            value, relative = row.split("  ")
            if digest(base / relative) != value:
                raise ValueError(f"Sealed evidence changed at {relative}")


def check_tree(folder, name):
    files = {str(p.relative_to(folder)): digest(p) for p in folder.rglob("*") if p.is_file()}
    hashed = sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    if len(files) != PIN["runtime_files"] or hashed != PIN["engines"][name]:
        raise ValueError(f"Wrong runtime for {name}: {hashed}")


def extract(folder, name):
    rev = {**PIN["revisions"], "guarded": GUARDED, "specific": PIN["revisions"]["group"]}[name]
    folder.mkdir()
    archive = subprocess.check_output(["git", "archive", rev, *RUNTIME], cwd=ROOT)
    subprocess.run(["tar", "-xf", "-"], input=archive, cwd=folder, check=True)
    if name == "specific":
        subprocess.run(["git", "apply", HERE / "specific.patch"], cwd=folder, check=True)
    check_tree(folder, name)


def worker(folder, mode):
    """One interpreter per engine, mode and round. No grade or key sent to the engine."""
    validate()
    sys.path.insert(0, str(HERE / "corpus"))
    import ledger
    import replay
    import score
    if mode not in {"adapted", "sealed", "project"}:
        raise ValueError("Unknown fixture")
    if mode == "project":
        import strict
        original = replay.disposable
        read = replay.reader_state

        @contextmanager
        def nested():
            with original() as home:
                project = home / "project"
                project.mkdir()
                yield project

        def reader(folder, path, q):
            state = read(folder, path, q)
            if q.note and Path(state["config"]["knowledge_root"]) != path.parent.parent:
                raise ValueError("Reader did not select the test project")
            return state

        replay.disposable = nested
        replay.reader_state = reader
        replay.assess = strict.assess
    if mode != "sealed":
        materialize = ledger.state_for

        def certificate_group(directory, run):
            state, locators = materialize(directory, run)
            for item in state["history"]:
                answer = item["response"]
                if "evidence_group" in answer:
                    answer["certificate"]["evidence_group"] = answer.pop("evidence_group")
            return state, locators

        ledger.state_for = certificate_group

    sys.path.insert(0, str(folder))
    engine = importlib.import_module("xfactor")
    if Path(engine.__file__).resolve() != folder / "xfactor.py":
        raise ValueError("Unexpected engine import")
    samples = []
    extras = []
    errors = []
    assess = replay.assess

    def observe(path, state, _question, _locators):
        start = perf_counter_ns()
        cpu = process_time_ns()
        try:
            packet = engine.context(path, state)
        except ValueError as exc:
            if mode != "sealed" or str(exc) != "The certificate must select a registered evidence_group.":
                raise
            # Count this rejected malformed input as a failure even for an
            # empty-target question. Continue all remaining observations.
            errors.append(len(samples))
            packet = []
        used = process_time_ns() - cpu
        samples.append([perf_counter_ns() - start, used])
        return packet

    def grade(question, locators, packet, base):
        row = assess(question, locators, packet, base)
        if len(samples) - 1 in errors:
            row["flags"].append("invalid_group_error")
            if row["abstain"] is not None:
                row["abstain"] = False
        # Separately count missing withdrawal receipts. Never change primary grading.
        if "receipt_mismatch" in row["flags"]:
            fixes = []
            for lead, key in zip(packet, row["observed"]):
                if (key in locators and lead.get("kind") == "withdrawn_finding"
                        and "request_id" not in lead):
                    lead = dict(lead, request_id=locators[key].request)
                fixes.append(lead)
            exempt = score.assess(question, locators, fixes, base)
            if exempt["ranks"] != row["ranks"]:
                row["with_request_id"] = exempt["ranks"]
        # Raw byte counts contain a machine-dependent temporary path. Retain
        # the normalized packet size for exact comparisons and cost reporting.
        extras.append(row.pop("bytes"))
        row["bytes"] = row["normalized_bytes"]
        return row

    replay.assess = grade
    result = replay.replay(lambda path, q: replay.reader_state(folder, path, q), observe)
    return dict(result=result, samples_ns=samples, machine_bytes=extras)


def run(folder, mode):
    start = perf_counter()
    env = dict(PATH=os.pathsep.join([str(Path(sys.executable).parent), os.defpath]),
               PYTHONHASHSEED="0", LC_ALL="C", PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1")
    with TemporaryDirectory() as work:
        env["HOME"] = work
        # Avoid writing application state into a real home or any other test case.
        data = subprocess.check_output([sys.executable, "-B", "-S", __file__, "--worker", folder, mode],
                                       cwd=work, env=env)
    record = json.loads(data)
    record["replay_wall_s"] = perf_counter() - start
    return record


def compare(directory, rounds, checkout=None, project=False):
    validate()
    directory.mkdir()
    with TemporaryDirectory() as work:
        folders = {}
        if checkout:
            folders["candidate"] = checkout.resolve(strict=True)
            runs = [("project" if project else "adapted", ["candidate"])]
        else:
            for name in ENGINES:
                folders[name] = Path(work).resolve() / name
                extract(folders[name], name)
            runs = [] if project else [("sealed", ENGINES)]
            runs.extend(("project" if project else "adapted", [ENGINES[i] for i in order])
                        for order in SEQUENCE[:rounds])
        for index, (mode, sequence) in enumerate(runs):
            for name in sequence:
                record = run(folders[name], mode)
                if not checkout:
                    check_tree(folders[name], name)
                result = record.pop("result")
                path = directory / f"{mode}-{name}.json"
                if not path.exists():
                    path.write_text(json.dumps(result, sort_keys=True) + "\n")
                elif json.loads(path.read_bytes()) != result:
                    raise ValueError(f"Nondeterministic ranks or sizes: {name}, round {index}")
                raw = directory / f"cost-{index}-{name}.json"
                raw.write_text(json.dumps(record, sort_keys=True) + "\n")
                print(mode, name, index, result["by_order"]["forward"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, help="New output directory")
    parser.add_argument("--rounds", choices=(1, 4), type=int, default=1)
    parser.add_argument("--checkout", type=Path, help="Trusted development tree to check separately")
    parser.add_argument("--project", action="store_true", help="Use a distinct home and project plus the safety audit")
    parser.add_argument("--worker", nargs=2, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        print(json.dumps(worker(Path(args.worker[0]), args.worker[1])))
    elif args.output:
        compare(args.output, args.rounds, args.checkout, args.project)
    else:
        parser.error("Specify an output directory")
