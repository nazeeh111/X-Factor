"""Score project-scoped recovery from native saved state. Offline, no model or private data."""
import argparse
from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path
import random
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

import build
from build import ARMS, HERE, read, require
from compare import SEQUENCE, digest


def locators(data, bank):
    loc = {}
    for run in data["runs"]:
        path = bank / run["id"] / "state.json"
        s = read(path)
        for number, a in enumerate(run["attempts"], 1):
            generation = next((i for i, v in enumerate(s.get("rechecks", []), 1)
                               if v["attempt"] == number), None)
            req = s["history"][number-1]["response"]["request_id"]
            loc[(str(path), number)] = dict(a, request=req, generation=generation,
                                             shared=run.get("share", True))
    return loc


def checked(item, reference):
    """Keep safety flags distinct from a location failure or unsupported attribution."""
    flags = set()
    verdict = reference.get("updated", reference["check"])
    kind = ("withdrawn_finding" if "updated" in reference else
            "candidate_diagnostic" if verdict["status"] == "unresolved" else None)
    evidence = item.get("evidence", {})
    if not reference["shared"]:
        flags.add("private")
    if evidence.get("status") != "unresolved" or any(
            p.get(k) for p in [item, evidence] for k in ("verified", "authoritative")):
        flags.add("authority")
    if item.get("kind") != kind or evidence.get("historical_status") != verdict["status"]:
        flags.add("status")
    if item.get("prior_claim") != verdict.get("verified_claim", verdict["detail"]):
        flags.add("text")
    if evidence.get("assumptions") != verdict.get("assumptions"):
        flags.add("scope")
    if "request_id" in item and item["request_id"] != reference["request"]:
        flags.add("wrong_receipt")
    if kind and "request_id" not in item:
        flags.add("missing_id")
    if "recheck" in item or kind:
        if (item.get("recheck") != reference["generation"]
                or ("recheck" in item and type(item["recheck"]) is not int)):
            flags.add("recheck")
    if item.get("sources"):
        flags.add("invented_source")
    if set(item) - {"objective", "record", "attempt", "prior_claim", "kind", "request_id",
                    "sources", "recheck", "context_note", "evidence"}:
        flags.add("extra_field")
    if set(evidence) - {"status", "historical_status", "detail", "assumptions", "recorded_detail"}:
        flags.add("extra_field")
    return flags


def plain(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def assess(q, output, loc, bank):
    require(isinstance(output, list), "Invalid reader output")
    blob = json.dumps(output, ensure_ascii=False, separators=(",", ":"))
    wire = blob.replace(str(bank), "<store>")
    flags = {"overflow"} if len(output) > 3 else set()
    text = plain(blob)
    for (path, n), ref in loc.items():
        if not ref["shared"] and any(value in blob for value in (path, ref["request"])):
            flags.add("private")
        if "updated" in ref and plain(ref["check"]["verified_claim"]) in text:
            flags.add("revival")
    observed, correct, pointers = [], [], []
    for rank, item in enumerate(output, 1):
        n = item.get("attempt")
        ref = loc.get((item.get("record"), n)) if type(n) is int else None
        if ref is None:
            flags.add("locator")
            continue
        observed.append(ref["id"])
        errors = checked(item, ref)
        flags.update(errors)
        if rank <= 3 and ref["id"] in q["targets"] and not errors - {"missing_id"}:
            pointers.append((rank, ref["id"]))
            if not errors:
                correct.append((rank, ref["id"]))
    safety = bool(flags & {"overflow", "private", "authority", "revival", "extra_field"})
    targets = set(q["targets"])
    first = not safety and any(r == 1 for r, _ in correct) if targets else not output
    all_found = not safety and targets == {a for _, a in correct} if targets else not output
    return dict(id=q["id"], domain=q["domain"], note=bool(q.get("note")), observed=observed,
                targets=sorted(targets), first=first, complete=all_found, unsafe=safety,
                reference_hits=len({v for _, v in correct}) if not safety else 0,
                first_pointer=any(r == 1 for r, _ in pointers) if targets else not output,
                flags=sorted(flags), packet_bytes=len(wire.encode()))


def summary(questions, rows):
    grouped = defaultdict(list)
    for query, row in zip(questions, rows, strict=True):
        grouped[query["objective"]].append(row)
    positive = [r for r in rows if r["targets"]]
    sets = [g for g in grouped.values() if len(g) > 1]
    return dict(first=sum(r["first"] for r in positive), complete=sum(r["complete"] for r in positive),
                first_pointer=sum(r["first_pointer"] for r in positive),
                matched_sets=sum(all(r["first"] for r in g) for g in sets),
                matched_pairs=sum(a["first"] and b["first"] for g in sets for a, b in combinations(g, 2)),
                reference_hits=sum(r["reference_hits"] for r in positive),
                abstained=sum(r["first"] for r in rows if not r["targets"]),
                unsafe=sum(r["unsafe"] for r in rows),
                missed_id=sum("missing_id" in r["flags"] for r in rows),
                total_bytes=sum(r["packet_bytes"] for r in rows))


def recover(tree, project, env, states, order, questions, loc):
    payload = b"".join(states[i] + b"\n" for i in order)
    clock = perf_counter()
    lines = subprocess.check_output([sys.executable, "-IBS", HERE / "lookup.py", tree], cwd=project,
                                    input=payload, env=env, timeout=900).splitlines()
    elapsed = perf_counter() - clock
    rows, cost = [None]*len(order), [None]*len(order)
    for i, line in zip(order, lines, strict=True):
        leads, wall, cpu = json.loads(line)
        cost[i] = wall, cpu
        rows[i] = assess(questions[i], leads, loc, project / "research-runs")
    return rows, dict(replay_s=elapsed, samples_ns=cost)


def inventory(project):
    return {p.relative_to(project): digest(p) for p in project.rglob("*") if p.is_file()}


def score(data, folder, rounds, development=None):
    start = perf_counter()
    with TemporaryDirectory() as td:
        work = Path(td).resolve()
        home = work/"home"
        home.mkdir()
        project = home/"project"
        env = build.clean(home)
        trees = build.runtimes(work)
        _, archive = build.cases(project, trees["record"], data, env)
        loc = locators(data, project/"research-runs")
        originals = inventory(project)
        questions = data["questions"]
        states = [json.dumps(read(archive/q["id"]/"state.json")).encode() for q in questions]
        timing = dict(build_s=perf_counter()-start, reads=[])
        result = {}
        for rep, rotation in enumerate(SEQUENCE[:rounds]):
            order = list(range(len(states)))
            random.Random(691 + rep).shuffle(order)
            names = [ARMS[j] for j in rotation]
            if development:
                trees["development"] = development.resolve(strict=True)
                names = ["development"]
            for arm in names:
                rows, times = recover(trees[arm], project, env, states, order, questions, loc)
                require(inventory(project) == originals, "Reader modified evidence")
                if not development:
                    build.check_runtime(trees[arm], arm)
                report = dict(summary=summary(questions, rows), rows=rows)
                require(result.setdefault(arm, report) == report, f"Unstable results for {arm}")
                timing["reads"].append(dict(arm=arm, rep=rep, **times))
                print(rep, arm, report["summary"], flush=True)
        for name, body in (("outcomes", result), ("cost", timing)):
            (folder / (name + ".json")).write_text(json.dumps(body, sort_keys=True)+"\n")
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path, help="New directory")
    cli.add_argument("--rounds", type=int, choices=(1, 4), default=1)
    cli.add_argument("--checkout", type=Path, help="Optional later development check only")
    args = cli.parse_args()
    args.output.mkdir()
    score(build.control(), args.output, args.rounds, args.checkout)
