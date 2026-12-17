"""Time interrupted computations on isolated real ledgers, with no model calls."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import resource
import shutil
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT)]
import verify
import xfactor


def require(value, why):
    if not value:
        raise ValueError(why)


def encoded(data):
    return (json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode()


def read(path):
    return json.loads(path.read_bytes())


def clock():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.monotonic(), time.process_time() + children.ru_utime + children.ru_stime


def spent(start):
    wall, cpu = clock()
    return dict(wall_s=round(wall-start[0], 6), cpu_s=round(cpu-start[1], 6))


def observations(case, version):
    out = case["original"].copy()
    for changed, edit in zip(version, case["revisions"], strict=True):
        if changed == "1":
            out[edit["group"]] = edit["replacement"]
    return out


def propose(compute, field, node, sources, known):
    parents = {p: known[p] for p in node["parents"]}
    local = sources[node["group"]] if node["group"] else None
    answer = compute(field, node["id"], local, parents)
    require(type(answer) is int, "Expected a scalar integer")
    return answer


def direct(field, nodes, data, compute):
    out = {}
    for node in nodes:
        out[node["id"]] = propose(compute, field, node, data, out)
    return out


class Ledger:
    """One command at a time through the public parser. Only the process is shared."""

    def __init__(self, root):
        self.root = root
        self.run = root/"run"
        self.commands = self.submitted = self.returned = 0

    def call(self, action, *values):
        args = [action, *(["--run"] if action == "start" else []), str(self.run), *map(str, values)]
        result = io.StringIO()
        self.commands += 1
        with redirect_stdout(result):
            xfactor.main(args)
        text = result.getvalue()
        self.returned += len(text.encode())
        return json.loads(text)

    def install(self, field, case, sources, checker, brief):
        self.root.mkdir()
        shutil.copyfile(HERE/"verify.py", self.root/"verify.py")
        shutil.copyfile(checker, self.root/"independent.py")
        (self.root/"brief.md").write_bytes(brief)
        model = dict(field=field, nodes=case["nodes"], objective=case["objective"])
        (self.root/"graph.json").write_bytes(encoded(model))
        (self.root/"observations").mkdir()
        self.refresh(sources)
        groups = {name: ["observations/"+name+".json"] for name in sources}
        groups["_definition"] = ["graph.json"]
        config = dict(verifier=[sys.executable,"-IBS","verify.py"], memory=False, knowledge="isolated",
                      evidence_files=["graph.json","brief.md","verify.py","independent.py"],
                      evidence_groups=groups)
        path = self.root/"config.json"
        path.write_bytes(encoded(config))
        self.call("start", "--config", path, "--native", "--steps", 4*len(case["nodes"]), case["objective"])

    def refresh(self, sources, missing=None):
        for name, value in sources.items():
            path = self.root/"observations"/(name+".json")
            if name == missing:
                path.unlink()
            elif not path.exists() or path.read_bytes() != encoded(value):
                path.write_bytes(encoded(value))

    def submit(self, packet, field, node, value, links, more):
        reply = dict(request_id=packet["request_id"], strategy="Recompute from the declared inputs.",
                     claim=verify.statement(field, node, value), sources=["Provided research brief and observations"],
                     certificate=dict(node=node["id"], value=value,
                                      evidence_group=node["group"] or "_definition"))
        if node["parents"]:
            reply["depends_on"] = [links[p] for p in node["parents"]]
        path = self.root/"proposal.json"
        raw = encoded(reply)
        path.write_bytes(raw)
        self.submitted += len(raw)
        return self.call("submit", path, *(["--next"] if more else []))

    def state(self):
        return read(self.run/"state.json")

    def cost(self, start):
        return dict(spent(start), commands=self.commands, submitted_bytes=self.submitted,
                    returned_bytes=self.returned, stored_bytes=sum(
                        p.stat().st_size for p in self.run.rglob("*") if p.is_file()))


def extract(trace, field, nodes):
    """Read only effective conclusions. A claim is reusable with its own exact valid parents."""
    known, links = {}, {}
    index = {n["id"]: n for n in nodes}
    for row in trace["findings"]:
        if row["state"] != "current":
            continue
        name, value = json.loads(row["statement"])[1::2]
        node = index[name]
        require(type(value) is int and name not in known and row["status"] == "partial"
                and row["statement"] == verify.statement(field, node, value)
                and row["depends_on"] == [links[p] for p in node["parents"]],
                "Wrong node, meaning or active premises")
        known[name], links[name] = value, row["attempt"]
    return known, links


def fill(desk, field, nodes, sources, compute, prior=None):
    known, links = ({}, {}) if prior is None else extract(prior, field, nodes)
    needed = [n for n in nodes if n["id"] not in known]
    if needed:
        packet = desk.call("next")
        pos = len(desk.state()["history"])
        for i, node in enumerate(needed, 1):
            value = propose(compute, field, node, sources, known)
            packet = desk.submit(packet, field, node, value, links, i < len(needed))
            known[node["id"]], links[node["id"]] = value, pos+i
    return len(needed)


def confirm(desk, field, nodes, expected):
    trace = desk.call("trace")
    values, _ = extract(trace, field, nodes)
    require(values == expected and len(values) == len(nodes), "Incomplete or incorrect result")
    require(trace == desk.call("trace"), "A second read changed the result")
    return hashlib.sha256(encoded(values)).hexdigest()


def joint(directory, field, case, mode, compute, checker, brief, reference, change="11"):
    start = clock()
    sources = observations(case,"00")
    nodes = case["nodes"]
    desk = Ledger(directory/"original")
    desk.install(field, case, sources, checker, brief)
    initial = fill(desk, field, nodes, sources, compute)
    before = confirm(desk, field, nodes, reference["00"])
    setup = desk.cost(start)
    old = desk.state()
    pins = encoded(old["history"])
    source = (desk.run/"state.json").read_bytes()
    del desk, old, sources
    start = clock()
    current = observations(case, change)
    inputs = dict(field=field, mode=mode, version=change, initial=setup, first_digest=before)
    if mode == "fresh":
        desk = Ledger(directory/"clean")
        desk.install(field, case, current, checker, brief)
        count = fill(desk, field, nodes, current, compute)
        checked = []
    else:
        desk = Ledger(directory/"original")
        desk.refresh(current)
        trace = desk.call("retest", *(["--all"] if mode == "all" else []))
        require("unavailable" not in trace, "Unexpected missing observations")
        checked = trace["rechecked"]
        count = fill(desk, field, nodes, current, compute, trace)
    result = confirm(desk, field, nodes, reference[change])
    edit = desk.cost(start)
    if mode == "fresh":
        require(source == (directory/"original/run/state.json").read_bytes(), "Old work overwritten")
    else:
        require(encoded(desk.state()["history"][:initial]) == pins, "Original receipts changed")
    return dict(inputs, correction=edit, rechecked=checked, new=count, reused=initial-count,
                calls=len(checked)+count, digest=result, whole_calls=initial+len(checked)+count,
                whole_cpu=round(setup["cpu_s"]+edit["cpu_s"],6),
                whole_wall=round(setup["wall_s"]+edit["wall_s"],6))


def trial(field, case, mode, compute, checker, brief, reference):
    with TemporaryDirectory() as tmp:
        return joint(Path(tmp).resolve(), field, case, mode, compute, checker, brief, reference)


if __name__ == "__main__":
    import fixture
    case = fixture.graph()
    values = {s: direct("example", case["nodes"], observations(case, s), fixture.answer)
              for s in ("00","10","01","11")}
    for mode in ("selective", "all", "fresh"):
        result = trial("example", case, mode, fixture.answer, Path(fixture.__file__), b"Arithmetic", values)
        print(json.dumps(result), flush=True)
