"""Local replay. Only the explicit run command imports a trusted checkout."""
import argparse
from contextlib import contextmanager
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from ledger import ORDERS, materialize
from questions import QUESTIONS
from score import assess, report
from sources import encode


def minimal_reader(q):
    return {"objective": q.prompt, "config": {"live_research": True, "memory": True}}


def reader_state(checkout, path, q):
    if not q.note:
        return minimal_reader(q)
    # Let the public CLI encode the context. No assumptions about note internals.
    # The project has no peers yet, and no checker or model is supplied.
    project = path.parent.parent
    goal = project / "goal.md"
    goal.write_text(q.prompt, encoding="utf-8")
    command = [str(checkout / "research"), "--native", "--goal-file", str(goal),
               "--run", str(path), "--context", q.note]
    result = subprocess.run(command, cwd=project, stdin=subprocess.DEVNULL,
                            capture_output=True, timeout=60, check=False)
    if result.returncode:
        raise RuntimeError(f"reader initialization failed, exit {result.returncode}: "
                           + result.stderr.decode("utf-8", "replace")[-600:])
    raw = (path / "state.json").read_bytes()
    state = json.loads(raw)
    if (state.get("objective") != q.prompt or q.note.encode("utf-8") not in raw or
            state["config"].get("memory") is False or not state["config"].get("live_research")):
        raise ValueError("public reader initialization did not retain the question, note or scope")
    return state


@contextmanager
def disposable():
    previous = Path.cwd()
    env = dict(os.environ)
    with tempfile.TemporaryDirectory(prefix="trial-") as name:
        base = Path(name).resolve()
        try:
            os.chdir(base)
            os.environ.clear()
            os.environ.update(HOME=str(base), PATH=os.pathsep.join((str(Path(sys.executable).parent), os.defpath)),
                              TMPDIR=str(base), XDG_CONFIG_HOME=str(base), PYTHONDONTWRITEBYTECODE="1",
                              PYTHONNOUSERSITE="1", PYTHONHASHSEED="0", LC_ALL="C")
            yield base
        finally:
            os.chdir(previous)
            os.environ.clear()
            os.environ.update(env)


def replay(initialize, respond, audit=None):
    rows = []
    for index, question in enumerate(QUESTIONS, 1):
        for order in ORDERS:
            with disposable() as base:
                path = base / "research-runs" / "reader"
                path.parent.mkdir()
                state = initialize(path, question)
                path.mkdir(exist_ok=True)
                locators = materialize(path, question.domain, order)
                if audit:
                    audit(path, question, locators, order)
                packet = respond(path, state, question, locators)
                row = assess(question, locators, packet, base)
                tasks = {locators[k].item.kind for k in question.targets}
                task = ("abstention" if not tasks else "multiple" if len(question.targets) > 1
                        else next(iter(tasks)))
                row.update(id=index, order=order, task=task, note=bool(question.note), domain=question.domain)
                rows.append(row)
    return report(rows)


def live(checkout):
    checkout = checkout.resolve(strict=True)
    if not (checkout / "xfactor.py").is_file() or not (checkout / "research").is_file():
        raise ValueError("provide a trusted checkout containing xfactor.py and research")
    sys.path.insert(0, str(checkout))
    engine = importlib.import_module("xfactor")
    if Path(engine.__file__).resolve() != (checkout / "xfactor.py").resolve():
        raise RuntimeError("unexpected engine import")
    return replay(lambda path, q: reader_state(checkout, path, q),
                  lambda path, state, _q, _locators: engine.context(path, state))


def main():
    parser = argparse.ArgumentParser()
    modes = parser.add_subparsers(dest="mode", required=True)
    run = modes.add_parser("run", help="only after unsealing, use a trusted frozen checkout")
    run.add_argument("checkout", type=Path)
    run.add_argument("output", type=Path)
    test = modes.add_parser("test", help="mock controls, never loads an engine")
    test.add_argument("--sources", type=Path, help="optional public input checkout for digest audit")
    test.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.mode == "test":
        from controls import tests
        results = tests(args.sources)
    else:
        results = live(args.checkout)
    if args.output:
        with args.output.open("xb") as stream:
            stream.write(encode(results) + b"\n")
    print(json.dumps(results.get("summary", results), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
