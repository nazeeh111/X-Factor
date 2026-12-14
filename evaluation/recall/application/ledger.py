"""Obtain suggestions from frozen readers over the same submitted, rechecked records."""
from argparse import ArgumentParser
import ast
import gzip
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "selection")]
import trial
from trial import build, compare, confirm, run
from grade import assess, catalogue, dump
from view import decode, digest, load, require

ENGINE = {"frozen": "45fef7e96c6bfeaa657dfe7e4381d8e22ce9542a",
          "automatic": "365272caa105cb46c53207769400e7ef8b4eed5d",
          "browse": "df5d4a9c214d8359f007d6eeb26484d3406d11a9"}


def restricted(src, dest, ids):
    """Physically remove all private input rows and profiles before registration."""
    text = (src / "oracle.py").read_text()
    assignments = {n.targets[0].id: n for n in ast.parse(text).body if isinstance(n, ast.Assign)}
    lines = text.splitlines(keepends=True)
    keep = ids
    for name in ("_INPUTS", "_PROFILES"):
        node = assignments[name]
        table = ast.literal_eval(node.value)
        rows = {k: v for k, v in table.items() if k in keep}
        require(set(rows) == keep and len(rows)*5 == 4*len(table), "Unexpected private partition")
        lines[node.lineno-1:node.end_lineno] = [f"{name} = {rows!r}\n"]
        keep = {v[0] for v in rows.values()}
    dest.mkdir()
    (dest / "oracle.py").write_text("".join(lines))


def inputs(data, reverse, remove):
    rows = sorted(data["runs"], key=lambda r: digest(("desk/"+r["id"]).encode()), reverse=reverse)
    # Keep chronology within an investigation. Reverse the ledger order on disk.
    runs = [dict(r, id=f"entry{i:02d}") for i, r in enumerate(rows) if not remove or r["share"]]
    questions = [{"id": f"task{i}", "objective": q["objective"], "note": q.get("note", "")}
                 for i, q in enumerate(data["questions"])]
    return dict(runs=runs, questions=questions)


def browser(tree, project, env, states, loc, refs):
    ids = {r["request"]: r["id"] for r in loc.values()}
    paths = {source: Path(source).parent.name for source, _ in loc}
    rows = subprocess.check_output([sys.executable, "-IBS", HERE / "search.py", tree],
                                   input=b"\n".join(states)+b"\n", cwd=project, env=env, timeout=1800)
    stream = iter(rows.splitlines())
    cost = []

    def take():
        raw, wall, cpu = decode(next(stream))
        cost.append(dict(wall_ns=wall, cpu_ns=cpu))
        return raw

    listed = {}
    page = 1
    while True:
        batch = take()
        require(batch["page"] == page and batch["status"] == "unresolved", "Wrong catalogue page")
        for group in batch["runs"]:
            for row in group["findings"]:
                ref = row.pop("ref")
                require(ref not in listed and not row.get("preview"), "Repeated or truncated record")
                listed[ref] = (group["objective"], row)
        if page == batch["pages"]:
            break
        page += 1
    require(len(listed) == batch["matches"] == sum(x["shared"] for x in refs.values()),
            "Wrong or incomplete public listing")
    aliases = {}
    for i in range(0, len(listed), 3):
        packet = run.normalise(take(), ids, paths)
        for ref, item in zip(list(listed)[i:i+3], packet, strict=True):
            source = refs[item["record"], item["attempt"]]
            require(source["shared"] and dump(item) == dump(source["expected"]),
                    "Picker returned noncurrent evidence")
            ev = item["evidence"]
            view = dict(text=item["prior_claim"], attempt=item["attempt"],
                        kind=item.get("kind", ev["historical_status"]))
            if "recheck" in item:
                view["recheck"] = item["recheck"]
            for name in ("assumptions", "recorded_detail"):
                if name in ev:
                    view[name] = ev[name]
            require(listed[ref] == (item["objective"], view), "Wrong evidence summary")
            aliases[ref] = source["id"]
    require(len(set(aliases.values())) == len(listed), "Duplicate assignment")
    ranks = []
    for _ in states:
        result = take()
        require(result["status"] == "unresolved" and result["page"] == 1, "Unexpected page")
        selected = []
        for group in result["runs"]:
            for row in group["findings"]:
                ref = row.pop("ref")
                require(listed[ref] == (group["objective"], row), "Returned a changed record")
                selected.append(aliases[ref])
        require(len(set(selected)) == len(selected) == min(result["matches"], 8), "Wrong page length")
        ranks.append(selected)
    require(next(stream, None) is None, "Extra results")
    return list(aliases.values()), ranks, cost


def recover(sample, packets, expected):
    """Check each proposal separately before rendering a neutral version.

    An omitted receipt does not turn a correct location into a different record.
    Keep that omission in the audit. Never supply a superseded or private result.
    """
    ranks, warnings = [], []
    for index, (question, packet) in enumerate(zip(sample["questions"], packets, strict=True)):
        chosen = []
        require(isinstance(packet, list) and len(packet) <= 3, "Invalid automatic response")
        for position, item in enumerate(packet):
            result = assess(dict(question, domain="", targets=[]), [item], expected)
            flags = result["flags"]
            if flags:
                warnings.append([index, position, flags, result["unsafe"]])
            if not result["unsafe"]:
                name, = result["observed"]
                require(name not in chosen, "Duplicate proposal")
                chosen.append(name)
        ranks.append(chosen)
    return ranks, warnings


def elapsed(start):
    end = run.clock()
    return dict(wall=end[0]-start[0], child=end[1]-start[1])


def write(path, data):
    raw = dump(data).encode() + b"\n"
    with path.open("xb") as fd:
        fd.write(gzip.compress(raw, mtime=0) if path.suffix == ".gz" else raw)


def construct(home, src, data, reverse, remove):
    start = run.clock()
    writer = home / "writer"
    compare.extract(writer, "record")
    build.check_runtime(writer, "record")
    sample = inputs(data, reverse, remove)
    public_ids = {item["id"] for r in data["runs"] if r["share"] for item in r["attempts"]}
    if remove:
        build.SOURCE = home / "shared"
        restricted(src, build.SOURCE, public_ids)
    else:
        build.SOURCE = src
    project = home / "project"
    env = build.clean(home)
    _, archive = build.cases(project, writer, sample, env)
    loc = confirm.locators(sample, project / "research-runs")
    states = [dump(build.read(archive / q["id"] / "state.json")).encode() for q in sample["questions"]]
    references = catalogue(sample)
    before = confirm.inventory(project)
    withheld = {q["id"] for q in data["questions"]} | {r["id"] for r in data["runs"]}
    if remove:
        withheld |= {item["id"] for r in data["runs"] if not r["share"] for item in r["attempts"]}
    corpus = b"\n".join(states + [(project / p).read_bytes() for p in before])
    require(all(name.encode() not in corpus for name in withheld), "Query, origin or private ID in state")
    readings, faults, fingerprints = {}, {}, {}
    records, cost = {}, dict(registration=elapsed(start))
    for name, commit in ENGINE.items():
        tree = trial.snapshot(home, name, commit)
        fingerprints[name] = run.reader_hash(tree)
        start = run.clock()
        if name == "browse":
            order, selected, logs = browser(tree, project, env, states, loc, references[0])
            require(public_ids == set(order), "Bad public inventory")
            records["order"] = order
        else:
            packet, info = run.observe(tree, project, env, states, list(range(len(states))), loc)
            records[name] = packet
            selected, faults[name] = recover(sample, packet, references)
            logs = info["logs"]
        cost[name] = dict(elapsed(start), calls=logs)
        readings[name] = selected
        require(before == confirm.inventory(project) and run.reader_hash(tree) == fingerprints[name],
                "Reader modified archive or application")
    records.update(engines=fingerprints, flags=faults, ranks=readings)
    return records, cost


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--source", type=Path, default=HERE / "cases")
    parser.add_argument("--development", action="store_true", help="Use an exposed bank for an instrument check")
    parser.add_argument("--block", choices=("first", "second", "public"), required=True)
    args = parser.parse_args()
    dest = args.destination.resolve()
    dest.mkdir(exist_ok=True)
    source = args.source.resolve()
    if args.development:
        require(args.block == "first", "Use the first block for development")
        source = HERE.parent / "confirmation"
        # Use a subset of a public development bank without its labels.
        bank = trial.load("confirmation")
        data = dict(runs=[dict(r, share=r.get("share", True)) for r in bank["runs"][:4]],
                    questions=bank["questions"][:6])
    else:
        data = load(source)
    with TemporaryDirectory() as work:
        start = run.clock()
        clock = time.process_time()
        record, costs = construct(Path(work).resolve(), source, data, args.block == "second", args.block == "public")
        costs["total"] = dict(elapsed(start), parent=time.process_time()-clock)
    if args.block == "public":
        original = decode(gzip.decompress((dest / "first.json.gz").read_bytes()))
        require(dump(original) == dump(record), "Private data changed output")
    else:
        write(dest / (args.block + ".json.gz"), record)
    write(dest / (args.block + ".cost.json"), costs)
    print(args.block, digest(dump(record).encode()), costs["total"], flush=True)


if __name__ == "__main__":
    main()
