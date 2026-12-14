"""Test for question-ID and private-history shortcuts in the four pinned readers."""
import ast
from hashlib import sha256
from pathlib import Path
import random
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "selection"))
from report import observations
import trial
from trial import build, compare, confirm, dump, ensure, run


def public_only(bank, destination):
    rows = [r for r in bank["runs"] if r["share"]]
    public = {a["id"] for r in rows for a in r["attempts"]}
    blocked = {q["id"] for q in bank["questions"]}
    for r in bank["runs"]:
        if not r["share"]:
            blocked.add(r["id"])
            blocked.update(a["id"] for a in r["attempts"])
    ensure(len(rows) == 20 and len(public) == 96 and len(blocked) == 140, "Wrong partition")
    text = (HERE / "cases/oracle.py").read_text()
    [node] = [n for n in ast.parse(text).body if isinstance(n, ast.Assign)
              and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "CASES"]
    raw = ast.literal_eval(node.value)
    ensure(set(raw) - public <= blocked and len(raw) == 111 and public <= raw.keys(), "Wrong oracle")
    lines = text.splitlines(keepends=True)
    body = {k: row for k, row in raw.items() if k in public}
    lines[node.lineno - 1:node.end_lineno] = ["CASES = " + repr(body) + "\n"]
    destination.mkdir()
    (destination / "oracle.py").write_text("".join(lines))
    queries = [dict(id=f"item{i}", objective=q["objective"], note=q.get("note", ""))
               for i, q in enumerate(bank["questions"])]
    return dict(questions=queries, runs=rows), {s.encode() for s in blocked}


def exercise(home):
    start = run.clock()
    readers, hashes = trial.variants(home)
    writer = home / "record"
    compare.extract(writer, "record")
    build.check_runtime(writer, "record")
    sample = trial.load(trial.FRESH)
    build.SOURCE = home / "restricted"
    data, blocked = public_only(sample, build.SOURCE)
    project = home / "project"
    env = build.clean(home)
    # These directories are temporary copies, created only by this control.
    with TemporaryDirectory(dir=home) as stage:
        _, archive = build.cases(project, writer, data, env)
        states = [dump(build.read(archive / q["id"] / "state.json")).encode()
                  for q in data["questions"]]
        archive.rename(Path(stage) / "inputs")
    loc = confirm.locators(data, project / "research-runs")
    ensure(len(loc) == 96 and not archive.exists(), "Unexpected remaining evidence")
    before = confirm.inventory(project)
    material = b"\n".join([*states, *(str(p).encode() + b"\n" + (project / p).read_bytes()
                                         for p in before)])
    ensure(not any(i in material for i in blocked), "Excluded ID in evidence or state")
    elapsed = trial.elapsed(start)
    print("No question or private ID in the 120 states and", len(before), "files.", flush=True)
    print("Preparation", elapsed, flush=True)
    archive, timings = observations(HERE / "measurements", True)
    ensure(timings["readers"] == hashes, "Different reader trees")
    order = list(range(len(states)))
    random.Random(8451121).shuffle(order)
    for name in trial.HOLDOUT:
        packets, cost = run.observe(readers[name], project, env, states, order, loc)
        ensure(run.reader_hash(readers[name]) == hashes[name], "Modified reader")
        ensure(before == confirm.inventory(project), "Modified investigation")
        serialized = dump(packets)
        expected = archive[trial.FRESH][name]
        if serialized != dump(expected):
            ids = [q["id"] for q, a, b in zip(sample["questions"], packets, expected, strict=True)
                   if dump(a) != dump(b)]
            raise ValueError(f"{name} returned different packets for {ids}")
        print(name, len(packets), sha256(serialized.encode()).hexdigest(),
              sum(r["cpu_ns"] for r in cost["logs"]) / 1e9, cost["elapsed_s"], flush=True)
    print("Whole control", trial.elapsed(start))


if __name__ == "__main__":
    with TemporaryDirectory() as workspace:
        exercise(Path(workspace).resolve())
