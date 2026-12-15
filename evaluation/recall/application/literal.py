"""Replay literal researcher searches against rechecked on-disk histories.

Compare filter placement under identical queries and project state. Calls return
the complete match set even if the original researcher requested just one entry.
No commands from the trial logs are executed.
"""
from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic, process_time

HERE = Path(__file__).resolve().parent
OLD = "e5464c262ab6436826818381ccaef97e75244af5"
NEW = "87d45a2acb73c170aa70d2e3e39dcf9f245c5106"


def worker(revision):
    sys.path.insert(0, str(Path(revision).resolve()))
    import xfactor
    from integrations.prior_findings import browse

    bank = Path.cwd() / "research-runs"
    reader = bank / "reader"
    inputs = json.load(sys.stdin)
    state = inputs["state"]
    start = monotonic()
    initial_cpu = process_time()
    data, checked = [], 0
    for text in inputs["queries"]:
        pg, rows = 1, []
        while True:
            snapshots = {}
            def receipt(peer, number):
                nonlocal checked
                checked += 1
                return xfactor.attempt_receipt(peer, number, snapshots=snapshots)
            result = browse(xfactor.peer_records(reader, state, local_only=True),
                            receipt, literal=True, query=text, page=pg)
            for group in result["runs"]:
                for row in group["findings"]:
                    rows.append([group["objective"], row["attempt"], row["ref"]])
            if pg >= result["pages"]:
                if len(rows) != result["matches"] or result["status"] != "unresolved":
                    raise ValueError("Changed catalogue")
                break
            pg += 1
        data.append(rows)
    print(json.dumps(dict(rows=data, checked=checked,
                          cpu=process_time()-initial_cpu, wall=monotonic()-start)))


def measure(destination):
    sys.path.insert(0, str(HERE))
    import analysis
    import ledger
    from supply import line, write
    from desk import words
    from view import require, shared

    data, prepared = analysis.verified_inputs()
    public = shared(data)[1]
    queries = [event["request"][0][1] for _, _, _, run, _ in analysis.trials(prepared)
               for event in run["events"] if event["request"][0][0] == "find"]
    require(len(queries) == 1063, "Different sample")
    expected = {}
    visible = {ref:words(line("", item)) for ref, item in public.items()}
    for text in set(queries):
        request = words(text)
        require(request, "Blank search")
        expected[text] = {ref for ref, terms in visible.items() if request <= terms}
    results = dict(searches=len(queries), unique=len(expected), runs=[])
    build, compare = ledger.build, ledger.compare
    with TemporaryDirectory() as tmp:
        home = Path(tmp).resolve()
        start = ledger.run.clock()
        writer = home / "writer"
        compare.extract(writer, "record")
        build.check_runtime(writer, "record")
        project = home / "project"
        build.SOURCE = HERE / "cases"
        env = build.clean(home)
        sample = ledger.inputs(data, False, False)
        sample["questions"] = sample["questions"][:1]
        reader, states = build.cases(project, writer, sample, env)
        state = build.read(states / "task0" / "state.json")
        results["registration"] = ledger.elapsed(start)
        locators = {}
        for run in sample["runs"]:
            for n, item in enumerate(run["attempts"], 1):
                if run["share"]:
                    pin = run["objective"], n
                    require(pin not in locators, "Repeated title in this fixture")
                    locators[pin] = item["id"]
        trees = {k: ledger.trial.snapshot(home, k, tag) for k, tag in (("all", OLD), ("filter", NEW))}
        hashes = ledger.confirm.inventory(project)
        reference = None
        for index, name in enumerate(("all", "filter", "filter", "all")):
            order = queries[::-1] if index >= 2 else queries
            tree = trees[name]
            raw = subprocess.check_output([sys.executable, "-IBS", __file__, "--worker", tree],
                                          input=json.dumps(dict(state=state, queries=order)).encode(),
                                          cwd=project, env=env)
            report = json.loads(raw)
            rows = report.pop("rows")
            count, misses = 0, []
            for q, found in zip(order, rows, strict=True):
                actual = {locators[title, n] for title, n, _ in found}
                require(len(found) == len(actual), "Repeated record")
                count += len(actual)
                if actual != expected[q]:
                    misses.append([q, sorted(actual), sorted(expected[q])])
            require(not misses, f"Different literal match sets {misses[:3]}")
            if index >= 2:
                rows.reverse()
            if reference is None:
                reference = rows
            require(reference == rows and hashes == ledger.confirm.inventory(project),
                    "Filter order, references or histories changed")
            results["runs"].append(dict(report, method=name, matches=count))
            print(results["runs"][-1], flush=True)
        # Exercise the actual launcher, including both selection and source drift.
        tree = trees["filter"]
        first = next(i for i, rows in enumerate(reference) if len(rows) == 1)
        q = queries[first]
        folder = states / "task0"
        reader.rename(home / "placeholder")
        folder.rename(reader)
        def cli(*args):
            return json.loads(subprocess.check_output([sys.executable, "-IBS", tree / "research",
                              "--recall", reader, *args], cwd=project, env=env))
        page = cli("--find", q)
        token = page["runs"][0]["findings"][0]["ref"]
        require(page["matches"] == 1 and reference[first][0][2] == token, "CLI mismatch")
        selected, = cli("--pick", token)
        saved = build.read(Path(selected["record"]))
        record = saved["history"][selected["attempt"]-1]
        group = record["response"]["certificate"]["evidence_group"]
        source = Path(saved["cwd"]) / (group + ".json")
        require(source.resolve().is_relative_to(project), "Unexpected input path")
        original = source.read_bytes()
        source.write_bytes(original + b" ")
        require(cli("--find", q)["matches"] == 0, "Unregistered change survived")
        source.write_bytes(original)
        require(cli("--find", q) == page, "Restored source unavailable")
        print("Verified the public CLI and a changed input.")
    write(destination, results)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--worker"]:
        worker(sys.argv[2])
    elif len(sys.argv) == 2:
        measure(Path(sys.argv[1]))
    else:
        raise SystemExit("Supply a new results file")
