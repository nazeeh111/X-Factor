"""Reproduce retrieval components on a common, already verified collection."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import random
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
PINS = {
    "auto": "6829a49f628e5c12398dd364dddf4f6f2877cc6b",
    "somem": "8846a91616e55c382e91c2887ab402b4cfd5c6f6",
    "rank": "47aa3ddf8dc1ebeb7ef4e65f2b4536af44594099",
}


def require(test, message):
    if not test:
        raise ValueError(message)


def upstream(folders, temp):
    """Load precisely the pinned files, without downloading code or executing setup."""
    for line in (HERE / "external.sha256").read_text().splitlines():
        digest, name = line.split()
        if name.startswith("auto-source/"):
            key, path = "auto", name.removeprefix("auto-source/")
        elif name.startswith("retrieval/reader/"):
            key, path = "somem", "code/src/" + name.removeprefix("retrieval/reader/")
        else:
            require(name == "retrieval/rank_bm25.py", "Unexpected dependency")
            key, path = "rank", "rank_bm25.py"
        raw = subprocess.check_output(["git", "cat-file", "blob", PINS[key] + ":" + path],
                                      cwd=folders[key])
        require(sha256(raw).hexdigest() == digest, "Upstream source changed")
        dest = temp / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
    sys.path[:0] = [str(temp / n) for n in ("auto-source", "retrieval")]
    from agentmem.methods.automem import AutoMemMethod
    from agentmem.methods.dci_lite import DCILiteMethod
    from reader.retrieval.bm25 import MemoryBM25Index
    return {"automem": AutoMemMethod, "dci": DCILiteMethod, "somem": MemoryBM25Index}


def bank(label):
    data = json.loads((HERE / "observations" / (label + ".json")).read_bytes())
    report = {}
    for page in data["pages"]:
        for run in page["runs"]:
            for entry in run["findings"]:
                fields = [entry["text"], entry["kind"]]
                if "recorded_detail" in entry:
                    fields.append(entry["recorded_detail"])
                if "assumptions" in entry:
                    fields.append(json.dumps(entry["assumptions"], ensure_ascii=False, sort_keys=True))
                status = "reassessed" if "recheck" in entry else ""
                text = " ".join(fields + [status]).strip()
                require(entry["ref"] not in report and not entry.get("preview"), "Repeated or short record")
                require("source-id:" not in text, "Source marker in data")
                report[entry["ref"]] = (run["objective"], text)
    source = HERE.parent / label
    if label != "confirmation":
        source = source / "cases"
    queries = json.loads((source / "catalogue.json").read_bytes())["questions"]
    # Only the question and note are supplied to a retrieval method.
    return report, [" ".join([q["objective"], q.get("note", "")]).strip() for q in queries]


def somem_index(cls, docs, work, rerank):
    source = work / "sources/research.md"
    source.parent.mkdir()
    source.write_text("".join(f"<!-- source-id:{index} -->\n{title}\n{text}\n"
                              for index, (title, text) in enumerate(docs)))
    engine = cls(work, persist=False)
    require(len(engine.events) == len(docs), "Missing source events")

    def lookup(query):
        rows = engine.search(query, top_k=24, rerank=rerank)
        return [int(row["event_id"]) for row in rows]
    return lookup


def direct_index(cls, docs):
    engine = cls(top_k=24, enable_graph_query=False, max_context_chars=200000)
    require(not engine.llm_base_url and engine.top_k == 24, "Unexpected provider or method setting")
    records = "\n\n".join(f"Document {index} - {title}\n{text}"
                            for index, (title, text) in enumerate(docs))
    memory = engine.build(records)
    require(len(memory.records) == len(docs), "Wrong document count")
    for i, (record, (title, text)) in enumerate(zip(memory.records, docs, strict=True)):
        require(record.record_id == "d" + str(i) and text in record.content
                and title in record.content, "Wrong record mapping")

    def lookup(query):
        result = engine.answer(memory, query)
        require(len(result) < 200000, "Truncated search")
        indices = [int(i) for i in re.findall(r"(?m)^\[d(\d+)\] .*? \| score=", result)]
        require(indices and len(indices) <= 24, "Unexpected result envelope")
        return indices
    return lookup


def start():
    return time.process_time_ns(), time.perf_counter_ns()


def stop(initial):
    now = start()
    return dict(cpu_ns=now[0] - initial[0], wall_ns=now[1] - initial[1])


def block(methods, label, name, direction):
    items, qs = bank(label)
    order = list(items)
    random.Random(732249).shuffle(order)
    if direction:
        order.reverse()
    docs = [items[ref] for ref in order]
    with TemporaryDirectory() as td:
        now = start()
        if name in ("somem", "somem_plain"):
            lookup = somem_index(methods["somem"], docs, Path(td), name == "somem")
        else:
            lookup = direct_index(methods[name], docs)
        build = stop(now)
        results = []
        for q in qs:
            now = start()
            ids = lookup(q)
            cost = stop(now)
            require(len(set(ids)) == len(ids) and all(0 <= i < len(order) for i in ids),
                    "Invalid selection")
            results.append(dict(ids=[order[i] for i in ids], **cost))
    return dict(method=name, direction=direction, label=label, setup=build, rows=results)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    for name in PINS:
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    require(not any(s.startswith(("DCI_", "AUTOMEM_")) for s in os.environ), "Use clean settings")
    with TemporaryDirectory() as temp, args.destination.open("x") as output:
        code = upstream(vars(args), Path(temp))
        for label in ("confirmation", "transfer", "continuity", "continuation"):
            for rev in (0, 1):
                names = ["dci", "somem", "automem", "somem_plain"]
                if rev:
                    names.reverse()
                for name in names:
                    row = block(code, label, name, rev)
                    print(json.dumps(row, separators=(",", ":")), file=output, flush=True)
                    print(label, name, rev, len(row["rows"]), flush=True)
