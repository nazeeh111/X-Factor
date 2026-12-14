"""Compare which findings a reader could inspect before reaching a fixed input limit."""
from argparse import ArgumentParser
from collections import defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2]), str(HERE.parent / "selection"), str(HERE.parent / "transfer")]
from integrations.prior_findings import focus_terms, priority
import upstream
from grade import catalogue, dump, ensure
from report import table

BANKS = ("confirmation", "transfer", "continuity", "continuation")
UPSTREAM = ("dci", "somem", "automem", "somem_plain")
METHODS = ("browse", "without pairs", "title only", "equal terms")
SAVED = HERE / "observations"
RANKS = SAVED / "upstream.jsonl.gz"


def read(file):
    return json.loads(file.read_bytes())


def load(label):
    folder = HERE.parent / label
    data = read((folder if label == BANKS[0] else folder / "cases") / "catalogue.json")
    expected = {r["id"]: r["expected"] for r in catalogue(data)[0].values() if r["shared"]}
    sample = read(SAVED / (label + ".json"))
    rows = {}
    for page in sample["pages"]:
        for run in page["runs"]:
            title = run["objective"]
            for row in run["findings"]:
                ref = row["ref"]
                ensure(ref in expected and ref not in rows, "Wrong or repeated reference")
                lead = expected[ref]
                evidence = lead["evidence"]
                view = dict(text=lead["prior_claim"], ref=ref, attempt=lead["attempt"],
                            kind=lead.get("kind", evidence["historical_status"]))
                if "recheck" in lead:
                    view["recheck"] = lead["recheck"]
                for name in ("assumptions", "recorded_detail"):
                    if name in evidence:
                        view[name] = evidence[name]
                ensure(title == lead["objective"] and dump(view) == dump(row), "Wrong historical statement")
                rows[ref] = title, row
    ensure(rows.keys() == expected.keys(), "Missing shared record")
    docs, queries = upstream.bank(label)
    ensure(list(docs) == list(rows), "Inconsistent history")
    return rows, docs, queries, data["questions"], sample["clock"]


def inventory(rows):
    """Each lead is a complete line with a neutral, fixed-width receipt reference."""
    for i, (ref, (title, row)) in enumerate(rows.items()):
        line = dump(dict(row, ref=f"r{i:03}", objective=title)) + "\n"
        yield ref, line


def prices(label, rows, tokenizer):
    saved = read(SAVED / "tokens.json")[label]
    result = {}
    for ref, line in inventory(rows):
        n, h = saved[ref]
        ensure(type(n) is int and n > 0 and sha256(line.encode()).hexdigest() == h, "Token input changed")
        if tokenizer:
            ensure(n == len(tokenizer.encode_ordinary(line)), "Different token count")
        result[ref] = n
    ensure(saved.keys() == result.keys(), "Inconsistent prices")
    return result


def truncate(ranked, costs, limit):
    count = 0
    found = []
    for key in ranked:
        count += costs[key]
        if count > limit:
            break
        found.append(key)
    return found


def local(query, ordered, rows, docs, mode):
    words = focus_terms(query)
    ranked = []
    for ref in ordered:
        title, row = rows[ref]
        if mode == "browse":
            value = priority(words, title, row)
        else:
            subject = focus_terms(title)[0]
            direct = focus_terms(docs[ref][1])[0]
            if mode == "without pairs":
                value = 2 * len(words[0] & direct) + len(words[0] & (subject - direct))
            elif mode == "title only":
                value = len(words[0] & subject)
            else:
                value = len(words[0] & (direct | subject))
        if value:
            ranked.append((value, ref))
    ranked.sort(key=lambda p: p[0], reverse=True)
    return [ref for _, ref in ranked[:24]]


def summarize(ranks, questions, costs):
    result = [0] * 9
    for ids, q in zip(ranks, questions, strict=True):
        ensure(len(set(ids)) == len(ids) <= 24 and set(ids) <= costs.keys(), "Invalid choices")
        targets = set(q["targets"])
        page = truncate(ids, costs, 512)
        result[8] += sum(costs[ref] for ref in page)
        if not targets:
            result[7] += not page
            continue
        result[0] += int(bool(ids) and ids[0] in targets)
        result[1] += targets <= set(ids[:3])
        result[2] += targets <= set(ids[:8])
        for j, budget in enumerate((256, 512, 1024), 3):
            result[j] += targets <= set(truncate(ids, costs, budget))
        result[6] += len(set(page) & targets)
    return result


def upstream_rows(path, methods=UPSTREAM):
    with (gzip.open(path, "rt") if path.suffix == ".gz" else path.open()) as f:
        rows = [json.loads(line) for line in f]
    planned = [(label, rev, name) for label in BANKS for rev in (0, 1)
               for name in (methods[::-1] if rev else methods)]
    ensure([(row["label"], row["direction"], row["method"]) for row in rows] == planned,
           "Incomplete or reordered upstream comparison")
    result = {}
    for k, r in zip(planned, rows, strict=True):
        for entry in ([r["setup"]] if methods == UPSTREAM else []) + r["rows"]:
            ensure(all(type(entry[v]) is int and entry[v] > 0 for v in ("cpu_ns", "wall_ns")),
                   "Missing timing")
        result[k] = [row["ids"] for row in r["rows"]]
    return result


def report(tokenizer, repeat, other):
    external = upstream_rows(RANKS)
    local_file = SAVED / "local.jsonl.gz"
    measured = upstream_rows(local_file, METHODS)
    if other:
        ensure(external == upstream_rows(other), "Changed upstream ranks")
    stats = defaultdict(list)
    actual = []
    wanted = absent = references = 0
    for label in BANKS:
        rows, docs, qs, questions, clock = load(label)
        costs = prices(label, rows, tokenizer)
        wanted += sum(bool(q["targets"]) for q in questions)
        absent += sum(not q["targets"] for q in questions)
        references += sum(len(q["targets"]) for q in questions)
        for direction in (0, 1):
            order = list(rows)
            random.Random(732249).shuffle(order)
            if direction:
                order.reverse()
            for name in METHODS + UPSTREAM:
                ids = (external[label, direction, name] if name in UPSTREAM else
                       [local(query, order, rows, docs, name) for query in qs])
                if name in METHODS:
                    ensure(ids == measured[label, direction, name], "Changed local ranking")
                stats[name, direction].append(summarize(ids, questions, costs))

        ranked = [local(q, list(rows), rows, docs, "browse")[:8] for q in qs]
        probes = clock["queries"]
        ensure([r["ids"] for r in probes] == ranked, "Different live search order")
        if repeat:
            saved = read(SAVED / (label + ".json"))
            other_build = read(repeat / (label + ".json"))
            ensure(dump(other_build["pages"]) == dump(saved["pages"]) and
                   [r["ids"] for r in other_build["clock"]["queries"]] == ranked,
                   "Different repeated listing or search")
        row = summarize(ranked, questions, costs)
        searches = clock["queries"]
        all_calls = [*clock["pages"], *clock["selections"], *searches]
        ensure(all(r["cpu"] > 0 and r["wall"] > 0 and r["bytes"] > 0 for r in all_calls), "Clock")
        seconds = lambda entries: f"{sum(x['cpu'] for x in entries):.2f}"
        actual.append([label, len(rows), len(ranked), row[1], row[2],
                       sum(q["bytes"] for q in searches), seconds(searches), f"{clock['setup']['cpu']:.2f}",
                       seconds(clock["pages"]), seconds(clock["selections"])])
    output = ["# Availability of historical evidence at a fixed reading budget", "",
              f"Across {wanted} positive and {absent} empty requests there are {references} required records. "
              "The columns headed 3 and 8 count positive requests with every target inside that many records. "
              "The three token columns impose a per-query limit on complete lines instead.", ""]
    output.extend(["The last three columns use 512 tokens. They count individual target references available, "
                   "correct abstentions and all supplied evidence tokens across the bank. "
                   "Each cell gives the original shuffle and its reversal. Reversing document order "
                   "can change ties. These runs measure availability before any model selects sources.", ""])
    def paired(name, index):
        def summed(reverse):
            values = stats[name, reverse]
            if index is not None:
                return values[index]
            return list(map(sum, zip(*values, strict=True)))
        return [name, *(f"{a} / {b}" for a, b in zip(summed(0), summed(1), strict=True))]
    fields = ["Ranker", "First", "3", "8", "256 tokens", "512 tokens", "1024 tokens",
              "References", "Empty", "Tokens"]
    table(output, fields, [paired(name, None) for name in METHODS + UPSTREAM])
    output.extend(["## Ordering costs with the records already available", "",
                   "Lookup totals include both document orders and every miss. The source files were read "
                   "before the local ranking timer. The upstream timers include the selected methods’ own "
                   "search and rendering. Their setup includes index construction where applicable. "
                   "The independent CLI costs below include starting Python and validating live evidence.", ""])
    runtime = []
    for path, group in [(local_file, METHODS), (RANKS, UPSTREAM)]:
        with gzip.open(path, "rt") as raw:
            blocks = [json.loads(s) for s in raw]
        for name in group:
            tests = [record for record in blocks if record["method"] == name]
            setup = [r["setup"] for r in tests if "setup" in r]
            queries = [q for test in tests for q in test["rows"]]
            def seconds(items, field):
                return f"{sum(r[field] for r in items) / 1e9:.4f}" if items else "—"
            runtime.append([name, len(queries), seconds(setup, "cpu_ns"), seconds(queries, "cpu_ns"),
                            seconds(queries, "wall_ns")])
    table(output, ["Ranker", "Lookups", "Setup CPU s", "Query CPU s", "Query elapsed s"], runtime)
    output.extend(["## Actual command costs and coverage", "",
                   "The live command uses directory and attempt order to break ties and displays eight "
                   "records at a time for a search. Bytes cover the actual first pages, including the "
                   "headings and identifiers. CPU figures in seconds include process startup. Setup "
                   "includes writing all the histories. Listing every page without a query and resolving "
                   "every record in batches of up to three are separate controls.", ""])
    table(output, ["Bank", "Records", "Queries", "3", "8", "Query bytes", "Query CPU",
                   "Setup CPU", "List CPU", "Resolve CPU"], actual)
    for i, label in enumerate(BANKS):
        output.extend(["## " + label.capitalize(), ""])
        table(output, fields, [paired(name, i) for name in METHODS + UPSTREAM])
    return "\n".join(output)


def count(tokenizer):
    result = {}
    for label in BANKS:
        rows = load(label)[0]
        result[label] = {ref: [len(tokenizer.encode_ordinary(line)), sha256(line.encode()).hexdigest()]
                         for ref, line in inventory(rows)}
    return result


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--repeat", type=Path, help="New output directory from fixture.py")
    parser.add_argument("--upstream", type=Path, help="Fresh comparison JSONL from upstream.py")
    parser.add_argument("--retokenize", action="store_true", help="Requires tiktoken and the o200k_base data")
    args = parser.parse_args()
    encoder = None
    if args.retokenize:
        import tiktoken
        encoder = tiktoken.get_encoding("o200k_base")
    text = report(encoder, args.repeat, args.upstream)
    if args.check:
        ensure(text == (HERE / "coverage.md").read_text(), "Changed exposure report")
        print("Search order, source eligibility, token prices, costs and coverage agree.")
    else:
        print(text, end="")
