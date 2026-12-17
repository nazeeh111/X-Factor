"""Compare readers from pinned trees on the same native histories in separate processes."""
from argparse import ArgumentParser
import gzip
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
SUITE = HERE.parent
sys.path[:0] = [str(SUITE / "transfer"), str(SUITE)]
import build
import compare
import confirm
import run
from grade import assess, catalogue, dump, ensure, summary

PREVIOUS = "def995f9c491d596d61a2b66d5f677ee1408d28d"
CANDIDATE = "365272caa105cb46c53207769400e7ef8b4eed5d"
SOURCE = "integrations/prior_findings.py"
DEVELOPMENT = ("confirmation", "transfer", "continuity")
FRESH = "continuation"
HOLDOUT = ("previous", "lexical", "comparisons", "revision")
ALL = (*HOLDOUT, "diagnostics", "settings")


def snapshot(work, name, ref):
    root = work / name
    root.mkdir()
    archive = subprocess.check_output(["git", "archive", ref, *compare.RUNTIME], cwd=build.ROOT)
    subprocess.run(["tar", "-xf", "-"], cwd=root, input=archive, check=True)
    return root


def section(text, start, end):
    ensure(text.count(start) == 1 and text.count(end) == 1, "Ablation boundary changed")
    return text[text.index(start):text.index(end)]


def variants(work):
    old = snapshot(work, "previous", PREVIOUS)
    latest = snapshot(work, "revision", CANDIDATE)
    a, b = ((root / SOURCE).read_text() for root in (old, latest))
    compare_line = ("    compare = re.search", "    # One subject word")
    stage = section(b, "    if not failures:\n        if context_note", "    leads = []")
    comparisons = b.replace(stage, "")
    diagnostics = comparisons.replace(section(b, *compare_line), section(a, *compare_line))
    diagnostics = diagnostics.replace("score[0] * (1 if compare else .85)", "score[0]*0.85")
    settings = b.replace(section(b, "    # Comparisons can name", "    return ranked\n\n\ndef related_findings"), "")
    prefix = b[:b.index("    # Measure selectivity")]
    lexical = prefix + (
        "    from integrations.lexical import select\n"
        "    return select(candidates, objective, note_text, terms, WORD, claim_scope)\n")
    readers = {"previous": old, "revision": latest}
    for name, code in dict(lexical=lexical, diagnostics=diagnostics,
                           comparisons=comparisons, settings=settings).items():
        root = work / name
        shutil.copytree(latest, root)
        compile(code, SOURCE, "exec")
        (root / SOURCE).write_text(code)
        if name == "lexical":
            shutil.copyfile(SUITE / "transfer/lexical.py", root / "integrations/lexical.py")
        readers[name] = root
    hashes = {name: run.reader_hash(root) for name, root in readers.items()}
    ensure(len(set(hashes.values())) == len(ALL), "Missing treatment")
    return readers, hashes


def load(label):
    folder = SUITE / label
    if label == "confirmation":
        build.SOURCE = folder
        return build.control()
    build.SOURCE = folder / "cases"
    checksum = (folder / "commitment.sha256").read_text().split()[0]
    return run.seal(build.SOURCE, checksum)


def order(label, rep):
    if label == FRESH:
        return [HOLDOUT[i] for i in compare.SEQUENCE[rep]]
    names = list(ALL)
    random.Random("settings-" + label).shuffle(names)
    return names if rep == 0 else names[::-1]


def prepare(work, writer, label):
    home = work / ("evidence-" + label)
    home.mkdir()
    project = home / "project"
    env = build.clean(home)
    data = load(label)
    _, archive = build.cases(project, writer, data, env)
    loc = confirm.locators(data, project / "research-runs")
    states = [dump(build.read(archive / q["id"] / "state.json")).encode()
              for q in data["questions"]]
    return (project, env, states, loc), data


def historical(label):
    if label == FRESH:
        return None
    bank = label if label == "continuity" else "ranking"
    with gzip.open(SUITE / bank / "measurements/packets.json.gz", "rt") as handle:
        archive = json.load(handle)
    return (archive if label == "continuity" else archive[label])["revision"]


def elapsed(start):
    wall, cpu = run.clock()
    return {"wall": wall - start[0], "cpu": cpu - start[1]}


def measure(destination, fresh=False, live=False):
    start = run.clock()
    labels = (FRESH,) if fresh else DEVELOPMENT
    destination.mkdir()
    with TemporaryDirectory() as temp:
        home = Path(temp).resolve()
        readers, hashes = variants(home)
        writer = home / "record"
        compare.extract(writer, "record")
        build.check_runtime(writer, "record")
        clock = dict(readers=hashes, startup=elapsed(start), preparation={}, trials=[])
        answers = {}
        for label in labels:
            start = run.clock()
            (project, env, states, locations), data = prepare(home, writer, label)
            inventory = confirm.inventory(project)
            clock["preparation"][label] = elapsed(start)
            packets = answers[label] = {}
            prior = historical(label)
            truth = catalogue(data)
            qs = data["questions"]
            repetitions = 4 if fresh else 2
            for rep in range(repetitions + int(live)):
                indices = list(range(len(qs)))
                random.Random(f"read-{label}-{rep}").shuffle(indices)
                parity = rep == repetitions
                for name in (["checkout"] if parity else order(label, rep)):
                    reader = build.ROOT if parity else readers[name]
                    current, costs = run.observe(reader, project, env, states, indices, locations)
                    ensure(confirm.inventory(project) == inventory, "Modified investigation")
                    if not parity:
                        ensure(run.reader_hash(reader) == hashes[name], "Modified runtime")
                    if name == "previous" and prior is not None:
                        ensure(dump(prior) == dump(current), "Previous packet changed on " + label)
                    expected = packets["revision"] if parity else packets.setdefault(name, current)
                    ensure(dump(expected) == dump(current), "Unstable order or changed live runtime")
                    grades = [assess(q, p, truth) for q, p in zip(qs, current, strict=True)]
                    score = summary(qs, grades)
                    clock["trials"].append(dict(label=label, name=name, rep=rep, **costs))
                    (destination / "timings.json").write_text(dump(clock) + "\n")
                    (destination / "packets.json.gz").write_bytes(gzip.compress(dump(answers).encode(), mtime=0))
                    print(label, rep, name, score["first"], score["complete"], score["abstained"],
                          score["unsafe"], sum(row["packet_bytes"] for row in costs["logs"]), flush=True)


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--fresh", action="store_true", help="Run the registered transfer")
    cli.add_argument("--check-live", action="store_true", help="Also require byte parity with this checkout")
    args = cli.parse_args()
    measure(args.destination, args.fresh, args.check_live)
