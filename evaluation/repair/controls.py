"""Interruption and two-input drift probes. Check the diagnostics before timing repairs."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import experiment as harness
from experiment import Ledger, clock, confirm, encoded, fill, observations, require, spent
from verify import statement, verify


def adversarial(field, case, reference, independent):
    """Challenge every quantity with and without the exact required prerequisites."""
    model = dict(field=field, objective=case["objective"], nodes=case["nodes"])
    by_id = {node["id"]:node for node in case["nodes"]}
    errors = 0
    checked = 0
    for version, values in reference.items():
        sources = observations(case, version)
        for n, row in by_id.items():
            parents = {str(j):dict(status="partial", verified_claim=statement(field, by_id[k], values[k]))
                       for j,k in enumerate(row["parents"], 1)}
            cert = dict(node=n, evidence_group=row["group"] or "_definition", value=values[n])
            original = dict(objective=case["objective"], premises=parents,
                            response=dict(depends_on=list(map(int,parents)), certificate=cert,
                                          claim=statement(field, row, values[n])))

            def supported(packet):
                result = verify(packet, model, sources.__getitem__, independent)
                return result["status"] == "partial"

            require(supported(original), "Positive control rejected")
            checked += 1
            bad = [dict(original, objective="Unrelated question")]
            for value in (False, float(values[n]), str(values[n]), values[n]+1):
                wrong = deepcopy(original)
                wrong["response"]["certificate"]["value"] = value
                wrong["response"]["claim"] = statement(field, row, value)
                bad.append(wrong)
            for key, other in (("node", "unknown-id"), ("evidence_group", "wrong-input")):
                wrong = deepcopy(original)
                wrong["response"]["certificate"][key] = other
                bad.append(wrong)
            wrong = deepcopy(original)
            wrong["response"]["claim"] = statement(field, row, values[n]+1)
            bad.append(wrong)
            for position in parents:
                for change in ("absent", "unsupported", "units", "name"):
                    wrong = deepcopy(original)
                    item = wrong["premises"][position]
                    if change == "absent":
                        del wrong["premises"][position]
                        wrong["response"]["depends_on"].remove(int(position))
                    elif change == "unsupported":
                        item["status"] = "unresolved"
                    else:
                        label = json.loads(item["verified_claim"])
                        label[1 if change == "name" else 2] += "_other"
                        item["verified_claim"] = json.dumps(label, separators=(",", ":"))
                    bad.append(wrong)
            for packet in bad:
                require(not supported(packet), "Negative control accepted")
                errors += 1
    return dict(positive=checked, negative=errors)


def ground(nodes, altered):
    """Derive loss of support directly from the initial scientific dependency list."""
    changed = set()
    states, groups, invalid = {}, {}, {}
    numbers = {row["id"]:j for j,row in enumerate(nodes,1)}
    for j, row in enumerate(nodes, 1):
        inputs = sorted(numbers[p] for p in row["parents"] if numbers[p] in changed)
        if inputs:
            invalid[j] = inputs
        if row["group"] in altered:
            groups[j] = ["observations/"+row["group"]+".json"]
        if inputs or j in groups:
            changed.add(j)
        states[j] = "blocked" if inputs else "stale" if j in groups else "current"
    return states, groups, invalid


def compare_views(desk, nodes, changed, reverse=False, encoder=None):
    states, groups, invalid = ground(nodes, changed)
    original = (desk.run/"state.json").read_bytes()
    raw, timing = {}, {}
    for compact in ((True,False) if reverse else (False,True)):
        start = clock()
        view = desk.call("trace", *(["--impact"] if compact else []))
        costs = spent(start)
        wire = (json.dumps(view, ensure_ascii=False, indent=2)+"\n").encode()
        raw[compact] = view
        timing["compact" if compact else "full"] = dict(costs, bytes=len(wire),
            tokens=None if encoder is None else len(encoder.encode_ordinary(wire.decode())))
    require(original == (desk.run/"state.json").read_bytes(), "Trace modified a record")
    full = {r["attempt"]: r for r in raw[False]["findings"]}
    require({i:r["state"] for i,r in full.items()} == states, "Incorrect full trace states")
    observed = {i:r["changed_inputs"] for i,r in full.items() if r.get("changed_inputs")}
    require(all(groups.get(i) == g for i,g in observed.items()), "Spurious direct change")
    joined = {}
    for i, r in full.items():
        missing = sorted(p for p in r["depends_on"] if full[p]["state"] != "current"
                         or full[p]["claim_sha256"] != r["dependency_sha256"][str(p)])
        if missing:
            joined[i] = missing
    require(joined == invalid, "Joined full trace is missing a broken edge")
    small = {r["attempt"]: r for r in raw[True]["noncurrent"]}
    require(raw[True]["counts"] == Counter(states.values())
            and {n:r["state"] for n,r in small.items()} ==
            {i:s for i,s in states.items() if s!="current"}, "Wrong compact states")
    require({n:r["changed_inputs"] for n,r in small.items() if r.get("changed_inputs")} == groups,
            "Wrong compact input diagnostics")
    require({n:sorted(r["invalidated_by"]) for n,r in small.items() if r.get("invalidated_by")} == invalid,
            "Wrong incoming dependency diagnostics")
    require(all(small[i]["depends_on"] == full[i]["depends_on"] for i in small), "Changed dependency")
    return dict(timing, states=Counter(states.values()), edges=sum(map(len,invalid.values())),
                direct=len(groups), full_omitted=sorted(set(groups)-set(observed)))


def sequence(root, field, case, order, compute, checker, brief, reference, encoder=None):
    """Each re-entry reconstructs the public client from the saved run."""
    start = clock()
    desk = Ledger(root)
    data = observations(case, "00")
    nodes = case["nodes"]
    desk.install(field, case, data, checker, brief)
    fill(desk, field, nodes, data, compute)
    confirm(desk, field, nodes, reference["00"])
    original = desk.state()
    events = []
    for j, code in enumerate(order):
        missing = code == "missing"
        version = "11" if missing else code
        absent = case["revisions"][0]["group"] if missing else None
        updated = observations(case, version)
        desk = Ledger(root)
        desk.refresh(updated, absent)
        if not j:
            changed = {k for k in data if updated[k]!=data[k]}
            views = compare_views(desk, nodes, changed, reverse=version=="01", encoder=encoder)
        current = desk.call("retest")
        if missing:
            require(current.get("unavailable") and current["rechecked"], "No independent progress")
            pending = {r["attempt"] for r in current["findings"] if r["state"]!="current"}
            require(set(current["unavailable"]) <= pending, "Missing file confirmed")
            events.append(dict(step=code, rechecked=current["rechecked"], pending=len(pending),
                               unavailable=current["unavailable"]))
            continue
        require("unavailable" not in current, "Missing evidence after restoration")
        added = fill(desk, field, nodes, updated, compute, current)
        digest = confirm(Ledger(root), field, nodes, reference[code])
        events.append(dict(step=code, rechecked=current["rechecked"], added=added, digest=digest))
    require(desk.state()["history"][:len(nodes)] == original["history"], "Rewritten history")
    return dict(field=field, order=order, steps=events, views=views, cost=spent(start))


def controls(field, case, compute, checker, brief, reference, encoder=None):
    for order in (["11"], ["10","11"], ["01","11"], ["missing","11"]):
        with TemporaryDirectory() as home:
            yield sequence(Path(home).resolve()/"record",field,case,order,compute,checker,brief,reference,encoder)


if __name__ == "__main__":
    import fixture
    field = "example"
    case = fixture.graph()
    values = {s: harness.direct(field, case["nodes"], observations(case,s), fixture.answer)
              for s in ("00","10","01","11")}
    print(adversarial(field, case, values, fixture.answer), flush=True)
    for result in controls(field, case, fixture.answer, Path(fixture.__file__), b"Arithmetic", values):
        print(json.dumps(result), flush=True)
