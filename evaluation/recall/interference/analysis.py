"""Reconstruct issued requests and score deliveries against the two sealed readings."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import instrument
import seal

METHODS = ("direct", "frozen", "automatic", "browse", "somem", "only")
LEFT, RIGHT = "browse", "only"
LIMITS = dict(tokens=1536,elapsed=360,cpu=30)


def check(value, why):
    if not value:
        raise ValueError(why)


def inputs(base):
    from supply import assemble, compact, read
    from score import keys
    from view import blinded, decode, digest, load, pretty

    bank = load(base/"cases")
    public, mapping = blinded(bank)
    review = base/"review"
    check(pretty(public).encode() == (review/"evidence.json").read_bytes(), "Blinded packet differs")
    readings = keys(bank,(review/"predictions.json").read_bytes())
    measurements = base/"measurements"
    setup = assemble(bank, measurements)
    check(seal.cases(setup, readings) == read(HERE/"freeze.json"), "Wrong instrument or order")
    probes = [read(measurements/(n+".json")) for n in ("external","repeat")]
    for block,name in enumerate(("first","second")):
        recorded = read(measurements/(name+".json.gz"))
        check(not any(flag[3] for entries in recorded["flags"].values() for flag in entries),
              "One or more unsafe proposals")
        check(probes[0][block]["somem"]["ranks"] == probes[1][block]["somem"]["ranks"],
              "Different rank on repetition")
    # Cross-check the pure rebuild with the independent, sealed assessors.
    variants = {"author": readings[0], "second": readings[1]}
    stress = read(review/"stress.json")
    reverse = {v:k for k,v in mapping["records"].items()}
    qid = {v:k for k,v in mapping["questions"].items()}
    check(set(stress) == {"Q35","Q47","Q62"}, "Different ambiguity tests")
    for key in [*stress,"together"]:
        target = variants[key] = readings[0].copy()
        for label,item in stress.items():
            if key in (label,"together"):
                target[qid[label]] = item["answer"], sorted(reverse[k] for k in item["targets"])
    return bank, setup, variants, mapping["questions"]


def windows(folder, setup):
    from supply import compact, decode, digest, read, slot
    from score import verify
    closed = read(folder/"closed.json")
    runs = gzip.decompress((folder/"runs.jsonl.gz").read_bytes()).splitlines(keepends=True)
    check(len(closed) == len(runs) == len(setup[0]) == 96, "Incomplete comparison")
    for i, raw in enumerate(runs):
        key = seal.name(i)
        logged = decode(raw)
        check(key == logged["slot"] and digest(raw) == closed.pop(key)
              and raw == (compact(logged)+"\n").encode(), "Changed observer record")
        case = slot(setup,i)
        check((i==15)==(logged.get("terminal")=="interrupted")
              and (i!=16 or logged["terminal"]=="unopened"), "Wrong restart boundary")
        if i==15:
            from partial import inspect
            result = inspect(logged,case,key)
        elif logged.get("terminal") == "unopened":
            check(logged == dict(slot=key, terminal="unopened"), "Ambiguous missing start")
            result = dict(answer=None, status="unopened", delivered=[], bodies=[],
                          tokens=0, seconds=0.0, cpu=0.0)
        else:
            result = verify(logged,case,key)
        yield i,setup[0][i],case,logged,result


def visible(encoder, run, result):
    from supply import compact
    check(encoder.name == "o200k_base", "Different encoding")
    counts = dict(opening=0, replies=0, requests=0, submission=0, calculator=0)
    parts = iter(result["bodies"])
    for event in run.get("events",[]):
        command, body = event["request"]
        if command == ["finish"]:
            counts["submission"] += len(encoder.encode_ordinary(body))
        else:
            counts["requests"] += len(encoder.encode_ordinary(compact(event["request"])))
        if ("sent" in event and event["ack"] == "ok "+event["sha256"]
                and event["sent"] < run["allowance_ns"]):
            section = "opening" if command == ["start"] else "calculator" if command == ["calc"] else "replies"
            counts[section] += len(encoder.encode_ordinary(next(parts)))
    check(next(parts,None) is None, "Uncounted observation")
    return counts


def evaluate(base, work, encoder=None):
    instrument.materialize(work, seal.TOKENS)
    seal.runtime(work)
    from desk import TOKENS, CPU, WALL
    from score import grade, expected
    from supply import read
    check(LIMITS == dict(tokens=TOKENS,cpu=CPU,elapsed=WALL), "Different time or cost limits")
    bank, setup, variants, labels = inputs(base)
    original = {q["id"]:q for q in bank["questions"]}
    people, items, costs = [], [], {}
    for i, spec, case, run, result in windows(base/"measurements",setup):
        if encoder:
            costs[run["slot"]] = visible(encoder, run, result)
        mapping = setup[2][spec["block"]]["records"]
        delivered = set(result["delivered"])
        actions = Counter()
        failed, lost = 0, 0
        by_action = {}
        for event in run.get("events",[]):
            verb = event["request"][0][0]
            actions[verb] += 1
            if event.get("python",{}).get("status",0) != 0:
                failed += 1
            if "sent" not in event or event.get("ack") != "ok "+event["sha256"] or event["sent"] >= run["allowance_ns"]:
                lost += 1
                continue
            for ref in event["sources"]:
                by_action.setdefault(ref,set()).add(verb)
        check(set(by_action) == delivered, "Unaccounted delivered source")
        base_row = dict(trial=i+1, block=spec["block"], session=spec["session"],method=spec["method"])
        people.append(dict(base_row,slot=run["slot"],status=result["status"],commands=actions,failed=failed,
                           unconfirmed=lost,elapsed=result["seconds"],cpu=result["cpu"],tokens=result["tokens"],
                           start=run.get("clock"), observer=run.get("observer_cpu",0)/1e9,
                           setup=run.get("setup_ns",0)/1e9, records=len(result["delivered"]), distinct=len(delivered)))
        for rule, reading in variants.items():
            answers = expected(case, spec, mapping, reading)
            scores = grade(answers, result["answer"],delivered)
            for j, ref in enumerate(spec["questions"],1):
                q = f"Q{j}"
                needed = set(answers[q][1:]) if answers[q] else set()
                meta = original[ref]
                items.append(dict(base_row,rule=rule,id=labels[ref],question=q,domain=meta["domain"],
                                  note=bool(meta.get("note")),needed=len(needed),
                                  find_only=any(by_action.get(k)=={"find"} for k in needed),
                                  suggest_only=any(by_action.get(k)=={"suggest"} for k in needed),
                                  **scores[q]))
    check(len(people) == 96 and len(items) == 768*len(variants), "Incomplete result matrix")
    return people, items, costs


def subset(rows, method):
    return [r for r in rows if r["method"] == method]


def paired(rows, method=RIGHT):
    def keyed(arm):
        selected = subset(rows,arm)
        ans = {(r["block"],r["id"]):int(r["correct"]) for r in selected}
        check(len(ans)==len(selected),"Duplicate pair")
        return ans
    first, other = keyed(LEFT), keyed(method)
    check(first.keys() == other.keys(), "Nonmatching questions")
    delta = Counter(first[k]-other[k] for k in first)
    return delta[1],delta[0],delta[-1]


def cost(windows, field, penalize):
    return sum(LIMITS[field] if penalize and p["status"]!="received" else p[field] for p in windows)


def totals(rows):
    return dict(n=len(rows),full=sum(r["correct"] for r in rows),
                supported=sum(r["correct"] and r["positive"] for r in rows),
                positive=sum(r["positive"] for r in rows),
                absent=sum(r["correct"] and not r["positive"] for r in rows),
                available=sum(r["available"] and r["positive"] for r in rows),
                numbers=sum(r["number"] for r in rows),refs=sum(r["sources"] for r in rows),
                unsupported=sum(r["unseen"] or r["attempted"] and not r["positive"] for r in rows),
                unseen=sum(r["unseen"] for r in rows))


def preference(people, rows, penalize=True):
    def values(which):
        q = totals(subset(rows,which))
        t = cost(subset(people,which),"tokens",penalize)
        return q,t
    left,spent = values(LEFT)
    right,before = values(RIGHT)
    return (left["full"]>right["full"]>0 and left["supported"]>=right["supported"]
            and left["absent"]>=right["absent"] and spent*right["full"]<=before*left["full"])


def sensitivity(people, items):
    for name, key, keys in (("all","",["all"]),("session","session",range(8)),
                            ("field","domain",sorted({x["domain"] for x in items}))):
        for exclude in keys:
            group = [t for t in people if key != "session" or t[key] != exclude]
            remaining = [r for r in items if not key or r[key] != exclude]
            readings = [[r for r in remaining if r["rule"]==u] for u in ("author","second")]
            yield name,exclude,paired(readings[0]),paired(readings[1]),all(
                preference(group,a) for a in readings)
