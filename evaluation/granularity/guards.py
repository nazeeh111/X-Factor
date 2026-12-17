"""Test claim scope, partial progress and over-withdrawal before measuring repairs."""
from argparse import ArgumentParser
from copy import deepcopy
from itertools import combinations
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from driver import (FIELDS, METHODS, Desk, check, clock, confirm, direct, encoded, extract, fill,
                    graph, layout, load, observations, require, spent, visible)


def challenge(field, case, keys, method, other):
    model = graph(field, case, method)
    nodes = {n["id"]:n for n in case["nodes"]}
    good = bad = total = held = 0
    # Independent forward invalidation from every subset of observation groups.
    groups = list(case["original"])
    blocks = model["blocks"]
    for length in range(len(groups)+1):
        for subset in combinations(groups, length):
            actual, allowed = set(), set()
            for key, block in blocks.items():
                if not set(block["sources"]).intersection(subset) and set(block["parents"]) <= allowed:
                    allowed.add(key)
                    actual.update(block["members"])
            expected = visible(case["nodes"], set(subset))
            require(actual <= expected and (method == "one" or actual == expected), "Incorrect dependency closure")
    for version, answers in keys.items():
        data = observations(case, version)
        previous = {}
        for key, block in blocks.items():
            seen = []
            def read(name):
                seen.append(name)
                return data[name]
            def judge(p):
                seen.clear()
                value = check.verify(p, model, read, other)
                require(set(seen) <= set(block["sources"]), "Read an unrelated input")
                return value
            def reject(p):
                nonlocal bad
                require(judge(p)["status"] == "unresolved", "Wrong record accepted")
                bad += 1
            members = [nodes[n] for n in block["members"]]
            values = {n["id"]:answers[n["id"]] for n in members}
            parents = {str(i):previous[p] for i,p in enumerate(block["parents"],1)}
            reply = dict(claim=check.statement(field,key,members,values), depends_on=list(map(int, parents)),
                         certificate=dict(evidence_group=key,values=values))
            packet = dict(objective=model["objective"], response=reply, premises=parents)
            current = judge(packet)
            require(current["status"] == "partial" and set(seen) == set(block["sources"]), "Rejected valid claim")
            previous[key] = current
            good += 1
            reject(dict(packet, objective="A different objective"))
            reject(dict(packet, response=dict(reply, claim=reply["claim"]+" m")))
            reject(dict(packet, response=dict(reply, certificate=dict(reply["certificate"],evidence_group="absent"))))
            if parents:
                reject(dict(packet,premises={}))
                swapped = deepcopy(packet)
                swapped["premises"]["1"]["verified_claim"] += " "
                reject(swapped)
                withdrawn = deepcopy(packet)
                withdrawn["premises"]["1"]["status"] = "unresolved"
                reject(withdrawn)
            for name, value in values.items():
                total += 1
                held += len(values)-1
                for changed in (value+1, float(value), bool(value), str(value)):
                    alt = dict(values, **{name:changed})
                    wrong = dict(reply,certificate=dict(reply["certificate"],values=alt),
                                 claim=check.statement(field,key,members,alt))
                    reject(dict(packet,response=wrong))
                less = dict(values)
                del less[name]
                reject(dict(packet,response=dict(reply,certificate=dict(reply["certificate"], values=less))))
    return dict(records=good, quantities=total, rejected=bad, correct_siblings_held=held)


def missing(home, field, case, keys, method, brief, solver):
    model = graph(field, case, method)
    data = observations(case, "00")
    desk = Desk(home/"project")
    desk.start(model, data, brief)
    fill(desk, model, data, solver)
    initial = confirm(desk, model, keys["00"])
    history = encoded(desk.state()["history"])
    result = []
    for absent in data:
        desk.refresh(data, missing=absent)
        page = desk.call("retest", "--claims")
        current, _ = extract(page, model)
        expected = visible(case["nodes"], {absent})
        require(page.get("unavailable") and not page["rechecked"] and set(current) <= expected and
                all(current[n] == keys["00"][n] for n in current) and
                (method == "one" or set(current) == expected), "Incorrect behavior at outage")
        result.append([absent,len(current),len(expected)])
        desk.refresh(data)
        restored = desk.call("retest", "--claims")
        require(not restored["rechecked"] and not restored.get("unavailable") and
                confirm(desk,model,keys["00"]) == initial and encoded(desk.state()["history"]) == history,
                "Outage changed the record")
    return dict(missing=result)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--outages",action="store_true")
    args = parser.parse_args()
    cases, keys, brief, solver, other = load()
    for malformed in ([dict(id="a", group=None, parents=["b"])],
                      [dict(id="a", group=None, parents=[])]*2,
                      [dict(id="a", group="x", parents=[]), dict(id="b",group=None,parents=["a","a"])]):
        try:
            layout(malformed)
        except ValueError:
            continue
        raise ValueError("Invalid graph")
    for field in FIELDS:
        case, values = cases[field], keys[field]
        for method in METHODS:
            start = clock()
            if args.outages:
                with TemporaryDirectory() as temp:
                    metrics = missing(Path(temp).resolve(),field,case,values,method,brief,solver)
            else:
                metrics = challenge(field,case,values,method,other)
            print(json.dumps(dict(field=field,method=method,cost=spent(start),**metrics)),flush=True)
        if not args.outages:
            for rep in range(3):
                start = clock()
                for fn in (solver, other):
                    result = direct(field,case["nodes"],observations(case,"11"),fn)
                    require(result==values["11"], "Direct reproduction failed")
                print(json.dumps(dict(field=field,method="direct",block=rep+1,cost=spent(start))),flush=True)


if __name__ == "__main__":
    main()
