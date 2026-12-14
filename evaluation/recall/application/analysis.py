"""Verify the application archive without executing participant computations."""
from collections import Counter
import gzip
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from assignment import METHODS
from desk import CPU, TOKENS, WALL, words
from score import expected, grade, keys, verify
from seal import cases, name
from supply import assemble, compact, line, query, read, slot
from view import blinded, decode, digest, load, pretty, require

FOLDER = HERE / "measurements"
REVIEW = HERE / "review"
SEALED = "d7aa0e9a03d15e5b2af3e931e1309c6b746c418bc79d5ee8d8b5992c5d39d0cf"
DISPATCH = "1f4e1dd35d1337e8"


def verified_inputs():
    data = (HERE / "sealed.sha256").read_bytes()
    require(digest(data) == SEALED, "Different application archive")
    for row in data.decode().splitlines():
        key, item = row.split("  ")
        path = HERE / item
        require(not path.is_symlink() and digest(path.read_bytes()) == key, "Changed " + item)
    bank = load()
    prepared = assemble(bank, FOLDER)
    require(cases(prepared) == read(HERE / "freeze.json"), "Wrong instrument or assignments")
    for alternate in ("first", "second"):
        record = read(FOLDER / (alternate + ".json.gz"))
        require(not any(fault[3] for faults in record["flags"].values() for fault in faults),
                "Review suppressed or private proposals before comparing access")
    second = read(FOLDER / "repeat.json")
    original = read(FOLDER / "external.json")
    for i in (0, 1):
        for method in ("somem", "automem"):
            require(second[i][method]["ranks"] == original[i][method]["ranks"], "Unstable index")
    return bank, prepared


def readings(bank):
    plain, labels = blinded(bank)
    require(pretty(plain).encode() == (REVIEW / "evidence.json").read_bytes(), "Second reader input")
    author, second = keys(bank, (REVIEW / "predictions.json").read_bytes())
    result = {"author": author, "second": second}
    variants = read(REVIEW / "interpretations" / "sensitivity.json")
    for label, ref in variants["original_question_ids"].items():
        require(labels["questions"][ref] == label, "Wrong question in secondary analysis")
    for rule, variant in variants["variants"].items():
        key = author.copy()
        for label, replacement in variant["replace_for_this_sensitivity_only"].items():
            require(replacement == {"answer": None, "targets": []}, "Unknown alternative")
            key[variants["original_question_ids"][label]] = None, []
        result[rule] = key
    return result, labels["questions"]


def trials(prepared):
    order, public, outside, prices = prepared
    closed = read(FOLDER / "closed.json")
    raw = gzip.decompress((FOLDER / "runs.jsonl.gz").read_bytes())
    lines = raw.splitlines(keepends=True)
    require(len(order) == len(closed) == len(lines) == 96 and name(52) == DISPATCH, "Missing trial")
    for i, entry in enumerate(lines):
        require(digest(entry) == closed.pop(name(i)), "Changed completion receipt")
        run = decode(entry)
        case = slot(prepared, i)
        result = verify(run, case, name(i))
        yield i, order[i], case, run, result


def allocation(spec, run, result):
    commands = Counter()
    commands_with_results = Counter()
    info = set()
    suggestion = set()
    for event in run["events"]:
        op = event["request"][0][0]
        commands[op] += 1
        if event.get("sources") and event.get("ack") == "ok " + event["sha256"]:
            commands_with_results[op] += 1
            (suggestion if op == "suggest" else info).update(event["sources"])
    require(info | suggestion == set(result["delivered"]), "Mismatched visible evidence")
    failed = sum(item.get("python", {}).get("status", 0) != 0 for item in run["events"])
    censored = result["status"] != "received"
    return dict(slot=run["slot"], block=spec["block"], session=spec["session"], method=spec["method"],
                status=result["status"], elapsed=result["seconds"], tokens=result["tokens"], cpu=result["cpu"],
                setup=run["setup_ns"]/1e9, observer=run["observer_cpu"]/1e9,
                commands=dict(commands), hits=dict(commands_with_results), failed=failed,
                deliveries=len(result["delivered"]), distinct=len(set(result["delivered"])),
                from_suggest=suggestion - info, start=run["start"], clock=run["clock"],
                censored=censored)


def alternatives(trial, dispatch):
    if dispatch and trial["slot"] == DISPATCH:
        return dict(trial, status="capacity", censored=True)
    return trial


def cost(group, key, conservative=False):
    charge = {"cpu": CPU, "elapsed": WALL, "tokens": TOKENS}
    return sum(charge[key] if conservative and t["censored"] else t[key] for t in group)


def evaluate(bank, prepared):
    readings_map, aliases = readings(bank)
    fields = {q["id"]:q for q in bank["questions"]}
    observations, details = [], []
    for i, spec, case, run, result in trials(prepared):
        trial = allocation(spec, run, result)
        observations.append(trial)
        refs = prepared[2][spec["block"]]["records"]
        for rule, key in readings_map.items():
            goals = expected(case, spec, refs, key)
            marks = grade(goals, result["answer"], set(result["delivered"]))
            for j, ref in enumerate(spec["questions"], 1):
                pos = "Q" + str(j)
                item = fields[ref]
                targets = goals[pos][1:] if goals[pos] else []
                row = dict(id=aliases[ref], rule=rule, trial=i+1, question=pos, domain=item["domain"],
                           note=bool(item.get("note")), method=spec["method"], block=spec["block"],
                           session=spec["session"], needed=len(targets), slot=run["slot"],
                           only_suggest=bool(set(targets) & trial["from_suggest"]), **marks[pos])
                details.append(row)
    require(len(observations) == 96 and len(details) == 768*len(readings_map), "Incomplete grading")
    # The monotonic start is authoritative for within-session accounting. Check the actual dispatch order.
    require(all(left["start"] < right["start"] for left, right in zip(observations, observations[1:])),
            "Order differs from registration")
    return observations, details


def slice_rows(details, rule="author", dispatch=False):
    rows = []
    for x in details:
        if x["rule"] != rule:
            continue
        if dispatch and x["slot"] == DISPATCH:
            x = dict(x, correct=False, number=False, sources=False, attempted=False, unseen=False,
                     available=not x["positive"], only_suggest=False)
        rows.append(x)
    return rows


def score(rows):
    return dict(n=len(rows), full=sum(r["correct"] for r in rows),
                positive=sum(r["positive"] for r in rows),
                supported=sum(r["correct"] and r["positive"] for r in rows),
                abstain=sum(r["correct"] and not r["positive"] for r in rows),
                numbers=sum(r["number"] for r in rows), references=sum(r["sources"] for r in rows),
                unseen=sum(r["unseen"] for r in rows),
                available=sum(r["available"] and r["positive"] for r in rows),
                marginal=sum(r["correct"] and r["only_suggest"] for r in rows))


def method(rows, system):
    return [r for r in rows if r["method"] == system]


def preference(rows, sessions, dispatch=False):
    def totals(system):
        totals = score(method(rows, system))
        group = [alternatives(t, dispatch) for t in method(sessions, system)]
        return totals, cost(group, "tokens", dispatch)
    new, used = totals("browse")
    old, prior = totals("automatic")
    return (new["full"] > old["full"] > 0 and new["supported"] >= old["supported"]
            and new["abstain"] >= old["abstain"] and used * old["full"] <= prior * new["full"])


def paired(rows, left="browse", right="automatic"):
    def outcome(arm):
        group = method(rows, arm)
        result = {(r["block"], r["id"]): int(r["correct"]) for r in group}
        require(len(result) == len(group), "Duplicate paired comparison")
        return result
    a, b = outcome(left), outcome(right)
    require(a.keys() == b.keys(), "Unmatched comparison")
    changes = Counter(a[k]-b[k] for k in a)
    return changes[1], changes[0], changes[-1]


def coverage(bank, prepared):
    """Inspect the frozen ranking with no adaptive search or feedback."""
    for block in (0, 1):
        material, external, prices = prepared[1][block], prepared[2][block], prepared[3][block]
        content = {ref: words(line("", item)) for ref, item in material["records"].items()}
        titles = {ref: words(item["title"]) for ref, item in material["records"].items()}
        for item in bank["questions"]:
            targets = {external["records"][k] for k in item["targets"]}
            label = external["questions"][item["id"]]
            request = material["questions"][label]
            hints = {m: external["hints"][m][label] for m in METHODS}
            tokens = words(query(request))
            for view, index in (("titles", titles), ("overlap", content)):
                hints[view] = sorted((k for k in material["order"] if index[k] & tokens),
                                     key=lambda k: -len(index[k] & tokens))
            for system, ranking in hints.items():
                flags = {}
                for bound in (3, 8, 256, 512, 1024):
                    chosen, spent = [], 0
                    for ref in ranking:
                        if bound < 10:
                            if len(chosen) >= bound:
                                break
                        elif spent + prices[ref][0] > bound:
                            break
                        chosen.append(ref)
                        spent += prices[ref][0]
                    flags[bound] = bool(targets) and targets <= set(chosen)
                yield system, block, bool(targets), flags
