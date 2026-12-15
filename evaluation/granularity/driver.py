"""Run a paired correction on the public repair cases, one real verifier process per group."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
BANK = HERE.parent / "repair"
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(BANK), str(ROOT)]
import check
from layout import layout
from measure import inputs, FIELDS
from experiment import Ledger, clock, direct, encoded, observations, propose, require, spent
from integrations.continuation import expand
import xfactor

METHODS = ("each", "one", "inputs")
ROUTES = ("reuse", "fresh")


def schedule():
    for i in range(3):
        for j, field in enumerate(FIELDS[i:]+FIELDS[:i]):
            for k, method in enumerate(METHODS[i:]+METHODS[:i]):
                for route in (ROUTES if (i+j+k)%2 == 0 else ROUTES[::-1]):
                    yield dict(block=i+1, field=field, method=method, route=route)


def load():
    cases, keys, brief = inputs(BANK/"cases", BANK/"replication")
    sys.path[:0] = [str(BANK/"cases"), str(BANK/"replication")]
    import compute
    import independent
    require(Path(compute.__file__).resolve() == BANK/"cases/compute.py" and
            Path(independent.__file__).resolve() == BANK/"replication/independent.py", "Wrong source")
    return cases, keys, brief, compute.answer, independent.answer


def graph(field, case, method):
    return dict(field=field, objective=case["objective"], nodes=case["nodes"],
                blocks=layout(case["nodes"], method))


def visible(nodes, missing):
    affected = {n["id"] for n in nodes if n["group"] in missing}
    while True:
        more = {n["id"] for n in nodes if affected.intersection(n["parents"])} - affected
        if not more:
            return {n["id"] for n in nodes} - affected
        affected.update(more)


class Desk(Ledger):
    def __init__(self, root):
        super().__init__(root)
        self.replies = []
        self.expanded = 0

    def call(self, action, *args):
        self.commands += 1
        out = StringIO()
        with redirect_stdout(out):
            xfactor.main([action, *(["--run"] if action == "start" else []), str(self.run), *map(str, args)])
        data = out.getvalue()
        self.returned += len(data.encode())
        self.replies.append(data)
        return json.loads(data)

    def start(self, model, sources, brief):
        self.root.mkdir()
        for src in (HERE/"check.py", BANK/"replication/independent.py"):
            shutil.copyfile(src, self.root/src.name)
        (self.root/"graph.json").write_bytes(encoded(model))
        (self.root/"brief.md").write_bytes(brief)
        (self.root/"observations").mkdir()
        self.refresh(sources)
        groups = {k:["observations/"+s+".json" for s in row["sources"]] or ["graph.json"]
                  for k, row in model["blocks"].items()}
        config = dict(verifier=[sys.executable, "-IBS", "check.py"], knowledge="isolated", memory=False,
                      evidence_files=["graph.json","brief.md","check.py","independent.py"],
                      evidence_groups=groups)
        file = self.root/"config.json"
        file.write_bytes(encoded(config))
        self.call("start", "--config", file, "--native", "--steps", 80, model["objective"])

    def append(self, packet, model, key, items, links, more):
        group = model["blocks"][key]
        by_id = {n["id"]:n for n in model["nodes"]}
        members = [by_id[n] for n in group["members"]]
        reply = dict(request_id=packet["request_id"], strategy="Compute the requested quantities.",
                     claim=check.statement(model["field"], key, members, items),
                     certificate=dict(evidence_group=key, values=items),
                     sources=["Provided research brief and observations"])
        if group["parents"]:
            reply["depends_on"] = [links[k] for k in group["parents"]]
        data = encoded(reply)
        path = self.root/"submission.json"
        path.write_bytes(data)
        self.submitted += len(data)
        result = self.call("submit", path, *(["--changes"] if more else []))
        if not more:
            require(result["status"] == "partial", "Unconfirmed final certificate")
            return None
        result = expand(packet, result)
        self.expanded += len(json.dumps(result, indent=2, ensure_ascii=False).encode()) + 1
        return result


def extract(page, model):
    nodes = {n["id"]:n for n in model["nodes"]}
    known, links = {}, {}
    require(page["counts"].get("current", 0) == len(page["findings"]), "Incomplete read")
    for row in page["findings"]:
        key, values = check.values_from(row["statement"], model["field"], nodes, model["blocks"])
        parents = [links[p] for p in model["blocks"][key]["parents"]]
        require(row["state"] == "current" and row["status"] == "partial" and
                row["depends_on"] == parents and key not in links, "Invalid scope or stale parent")
        known.update(values)
        links[key] = row["attempt"]
    return known, links


def fill(desk, model, data, solver, previous=None):
    known, links = ({}, {}) if previous is None else extract(previous, model)
    todo = [k for k in model["blocks"] if k not in links]
    replaced = len(model["nodes"]) - len(known)
    if todo:
        packet = desk.call("next")
        start = len(desk.state()["history"])
        nodes = {n["id"]:n for n in model["nodes"]}
        for i, key in enumerate(todo, 1):
            items = {}
            for name in model["blocks"][key]["members"]:
                value = propose(solver, model["field"], nodes[name], data, known)
                known[name] = items[name] = value
            packet = desk.append(packet, model, key, items, links, i<len(todo))
            links[key] = start+i
    return len(todo), replaced


def confirm(desk, model, expected):
    full = desk.call("trace", "--claims")
    known, links = extract(full, model)
    require(known == expected and len(links) == len(model["blocks"]) and
            full == desk.call("trace", "--claims"), "Wrong answer or unstable read")
    return sha256(encoded(known)).hexdigest()


def trial(home, field, case, keys, brief, solver, method, route, encoder):
    begin = clock()
    model = graph(field, case, method)
    first = observations(case, "00")
    original = home/"old"
    desk = Desk(original)
    desk.start(model, first, brief)
    initial, _ = fill(desk, model, first, solver)
    confirm(desk, model, keys["00"])
    history = encoded(desk.state()["history"])
    raw = (desk.run/"state.json").read_bytes()
    setup = dict(desk.cost(begin), checks=initial)
    initial_replies = desk.replies
    del desk, model, first
    now = clock()
    model = graph(field, case, method)
    current = observations(case, "11")
    visible_before = None
    before = set()
    checks = 0
    if route == "fresh":
        desk = Desk(home/"new")
        desk.start(model, current, brief)
        prior = None
    else:
        desk = Desk(original)
        desk.refresh(current)
        eligible, _ = extract(desk.call("trace", "--claims"), model)
        remain = visible(case["nodes"], {edit["group"] for edit in case["revisions"]})
        require(set(eligible) <= remain and all(eligible[n] == keys["11"][n] for n in eligible),
                "Unjustified finding passed through a correction")
        require(method == "one" or set(eligible) == remain, "Unrelated work withheld")
        visible_before = len(eligible)
        before = set(eligible)
        prior = desk.call("retest", "--claims")
        require("unavailable" not in prior and before <= set(extract(prior, model)[0]), "Lost valid findings")
        checks = len(prior["rechecked"])
    added, values = fill(desk, model, current, solver, prior)
    key = confirm(desk, model, keys["11"])
    if route == "fresh":
        require((original/"run/state.json").read_bytes() == raw, "Lost previous run")
    else:
        require(encoded(desk.state()["history"][:initial]) == history, "Changed earlier receipts")
    correction = dict(desk.cost(now), before=visible_before, retests=checks, proposed_values=values,
                      proposals=added, checks=checks+added, expanded_bytes=desk.expanded)
    if route == "fresh":
        correction["stored_bytes"] += setup["stored_bytes"]
    if encoder:
        for row, messages in ((setup, initial_replies), (correction, desk.replies)):
            row["tokens"] = sum(len(encoder.encode_ordinary(text)) for text in messages)
    return dict(start=setup, edit=correction, digest=key)


def run(options):
    cases, keys, brief, solver, other = load()
    encoder = None
    if options.tokens:
        import tiktoken
        encoder = tiktoken.get_encoding("o200k_base")
    rows = list(schedule())
    require(rows == json.loads((HERE/"order.json").read_bytes()), "Unregistered job order")
    trials = [options.only-1] if options.only else range(len(rows))
    failed = 0
    with options.out.open("x") as stream:
        for index in trials:
            row = rows[index]
            header = dict(row, slot=index+1)
            print(json.dumps(dict(header, event="start")), file=stream, flush=True)
            t = clock()
            try:
                with TemporaryDirectory() as temp:
                    result = trial(Path(temp).resolve(), row["field"], cases[row["field"]], keys[row["field"]],
                                   brief, solver, row["method"], row["route"], encoder)
            except Exception as e:
                failed += 1
                print(index+1, repr(e)[:360], file=sys.stderr, flush=True)
                record = dict(error=type(e).__name__)
            else:
                record = dict(result=result)
            print(json.dumps(dict(header, event="end", total=spent(t), **record)), file=stream, flush=True)
    require(not failed, f"{failed} failed measurements")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--tokens", action="store_true")
    parser.add_argument("--only", type=int, choices=range(1,55))
    run(parser.parse_args())
