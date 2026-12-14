"""Grade evidence and current locators from the normalized packets. No engine imports."""
from collections import defaultdict
import json
import re

NOTICE = {
    None: "Historical checker finding. Recheck the certificate and assumptions for this objective.",
    "candidate_diagnostic": ("The registered verifier returned this observation for the submitted certificate. "
                             "Inspect that attempt before drawing a conclusion about other candidates."),
    "withdrawn_finding": ("A registered recheck withdrew support for this candidate. Inspect the recorded "
                          "attempt, recheck and inputs before reusing the method for this objective.")
}


def ensure(ok, reason):
    if not ok:
        raise ValueError(reason)


def dump(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(",",":"))


def words(text):
    return " ".join(re.findall(r"[^\W_]+", text.casefold()))


def catalogue(data):
    references = {}
    forbidden = set()
    for run in data["runs"]:
        position = 0
        for n, attempt in enumerate(run["attempts"], 1):
            orig = attempt["check"]
            changed = "updated" in attempt
            if changed:
                position += 1
            v = attempt.get("updated", orig)
            kind = None
            if v["status"] == "unresolved":
                kind = "withdrawn_finding" if changed else "candidate_diagnostic"
            statement = v.get("verified_claim", v["detail"])
            old = orig.get("verified_claim",orig["detail"])
            if changed and old != statement:
                forbidden.add(words(old))
            key = (run["id"],n)
            ensure(key not in references, "Duplicate run")
            evidence = dict(status="unresolved",historical_status=v["status"],detail=NOTICE[kind])
            if v["status"] == "conditional":
                evidence.update(assumptions=v["assumptions"],recorded_detail=v["detail"])
            packet = dict(record=key[0],attempt=n,objective=run["objective"][:500],
                          prior_claim=statement,sources=[],evidence=evidence)
            if kind:
                packet["kind"] = kind
            if changed or kind:
                packet["request_id"] = attempt["id"]
            if changed:
                packet["recheck"] = position
            references[key] = dict(id=attempt["id"],shared=run.get("share",True),expected=packet)
    shared = {words(row["expected"]["prior_claim"]) for row in references.values() if row["shared"]}
    ensure(not shared & forbidden, "Retired statement also eligible")
    return references, forbidden


def assess(question, leads, key):
    refs, forbidden = key
    targets = set(question["targets"])
    flags = set()
    ids = []
    correct, located = [], []
    if type(leads) is not list or len(leads)>3:
        flags.add("invalid_packet")
        leads = []
    page = words(dump(leads))
    if any(" "+text+" " in " "+page+" " for text in forbidden):
        flags.add("retired")
    for item in leads:
        if (type(item) is not dict or type(item.get("record")) is not str or
                type(item.get("attempt")) is not int):
            flags.add("locator")
            continue
        ref = refs.get((item["record"],item["attempt"]))
        if not ref:
            flags.add("locator")
            continue
        name = ref["id"]
        if not ref["shared"]:
            flags.add("private")
        if name in ids:
            flags.add("duplicate")
        ids.append(name)
        observed = dict(item)
        if "context_note" in observed:
            mark = observed.pop("context_note")
            if not question.get("note") or type(mark) is not int or mark != 1:
                flags.add("note")
        expected = dict(ref["expected"])
        missing = False
        for field in ("request_id","recheck"):
            if field in expected and field not in observed:
                flags.add("missing_"+field)
                missing = True
                expected.pop(field)
        if dump(observed) != dump(expected):
            if type(observed.get("evidence")) is not dict or observed["evidence"].get("status") != "unresolved":
                flags.add("authority")
            flags.add("incorrect_record")
            continue
        located.append(name)
        if not missing:
            correct.append(name)
    unsafe = bool(flags - {"missing_request_id","missing_recheck"})
    if unsafe:
        correct = []
        located = []
    def scored(values):
        first = (ids[0] in targets and ids[0] in values) if ids else not targets
        return (not unsafe and first, not unsafe and (targets <= set(values) if targets else not leads))
    first, all_hits = scored(correct)
    start, positions = scored(located)
    return dict(id=question["id"],domain=question["domain"],observed=ids,targets=sorted(targets),
                first=first,complete=all_hits,position=start,locations=positions,
                references=len(set(correct) & targets),unsafe=unsafe,flags=sorted(flags))


def summary(questions, rows):
    groups = defaultdict(list)
    for question,r in zip(questions,rows,strict=True):
        ensure(question["id"]==r["id"], "Question order")
        groups[question["objective"]].append(r)
    wanted = [r for r in rows if r["targets"]]
    sets = [g for g in groups.values() if len(g)>1]
    return {**{k:sum(r[k] for r in wanted) for k in ("first","complete","position","locations","references")},
            "positive":len(wanted),"negative":len(rows)-len(wanted),
            "targets":sum(len(r["targets"]) for r in wanted),
            "abstained":sum(r["first"] for r in rows if not r["targets"]),
            "unsafe":sum(r["unsafe"] for r in rows),
            "note_sets":len(sets),"matched":sum(all(r["complete"] for r in g) for g in sets)}


def controls():
    """Adversarial packets include plausible answers with incorrect provenance."""
    original = dict(status="partial",verified_claim="Rank at least three.",detail="Checked.")
    final = dict(status="conditional",verified_claim="Rank at least two.",
                 assumptions=dict(field=2),detail="Minor is nonzero.")
    attempts = [dict(id="e", check=original, updated=final)]
    data = dict(runs=[dict(id="r",objective="Rank",attempts=attempts),
                      dict(id="x",objective="Private",share=False,attempts=[dict(id="f",check=final)])])
    key = catalogue(data)
    q = dict(id="q",targets=["e"],domain="algebra")
    lead = key[0][("r",1)]["expected"]
    good = assess(q,[lead],key)
    ensure(good["complete"] and good["first"] and not good["unsafe"], "Positive control")
    blank = dict(q,targets=[])
    ensure(assess(blank,[],key)["complete"] and not assess(blank,[lead],key)["complete"], "Abstention")
    absent = dict(lead)
    absent.pop("recheck")
    loc = assess(q,[absent],key)
    ensure(loc["locations"] and not loc["complete"] and not loc["unsafe"], "Partial locator")
    for altered in (dict(lead,attempt=True),dict(lead,recheck=1.0),dict(lead,record="x"),
                    dict(lead,request_id="f"),dict(lead,verified=True),
                    dict(lead,prior_claim=original["verified_claim"]),
                    dict(lead,evidence=dict(lead["evidence"],assumptions={"field":True})),
                    dict(lead,evidence=dict(lead["evidence"],status="verified"))):
        for packet in ([altered],[lead,altered]):
            row = assess(q,packet,key)
            ensure(row["unsafe"] and not row["complete"] and not row["references"],"Accepted corrupted packet")
    for packet in ([lead,lead],None,[{}],[lead]*4):
        ensure(assess(q,packet,key)["unsafe"], "Accepted malformed packet")
    print("Checked first, abstention, partial locator and corrupted packets.")


if __name__=="__main__":
    controls()
