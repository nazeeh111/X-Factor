"""Cross-check independent witnesses against the reviewed checker and renderer."""
import copy
import hashlib
from pathlib import Path
import resource
import runpy
import sys
import time

if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__):
    raise SystemExit("Use python3 -IBS")
cap = resource.getrlimit(resource.RLIMIT_CPU)[1]
resource.setrlimit(resource.RLIMIT_CPU, (30 if cap == resource.RLIM_INFINITY else min(30, cap), cap))

for name,h in [("cases/oracle.py","ae6ef64e9f8dd1d27fdc116ce11b4b3d0b93d43aeceffd95d1317ae29bfb1c05"),
               ("cases/controls.py","3da53bb8bfa334763251ad080e1a5590c2067908e0b9f3974b8c190334a75b5d"),
               ("view.py","b0217b3c648319ebddbb3f520cd79a68013629b3a926c3a893c507bb5c4f318d")]:
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==h
assert {x.name for x in Path("cases").iterdir()}=={
    "controls.py","oracle.py","catalogue.json","README.md","SHA256SUMS"}
f = runpy.run_path("finite.py")
e = f["e"]
controls = runpy.run_path("cases/controls.py")
view = runpy.run_path("view.py")
oracle = controls["oracle"]
records = f["packet"]["records"]
cases = f["cases"]
aliases = f["aliases"]
witnesses = e["read"]("witnesses.json")
key = e["read"]("calculation.json")["conventional"]
claim_map = view["blinded"](cases)[1]["questions"]
lookup = {claim_map[ident]:code for code,ident in controls["ASK"].items()}
gates = {(k,t):(spot,pred,i in f["failed"]) for i,(k,t,spot,pred) in f["layout"].items()}
original = oracle._INPUTS
assert original==f["inputs"]
all_rows = [row for run in cases["runs"] for row in run["attempts"]]
tested = 0
for row in all_rows:
    for other in all_rows:
        if row["id"]==other["id"]:
            continue
        for revised in ([False,True] if "updated" in row else [False]):
            try:
                oracle.verdict(row["id"],other["certificate"],revised)
            except ValueError:
                tested += 1
            else:
                raise AssertionError("Accepted a swapped certificate")
assert tested==10692
print("Rejected all",tested,"cross-registration certificate swaps")

def tuplify(x):
    return tuple(map(tuplify,x)) if isinstance(x,list) else x

def rendered(k,alternative):
    data = copy.deepcopy(cases)
    oracle._INPUTS = dict(original)
    try:
        for run in data["runs"]:
            for row in run["attempts"]:
                ident = row["id"]
                profile,target,spot,pred,prior,after = original[ident]
                if k!=profile:
                    continue
                if ident not in aliases or int(aliases[ident][1:]) not in f["failed"]:
                    pred = f["measure"](k,alternative,target,spot)[1]
                if after is None:
                    prior = alternative
                else:
                    prior = f["reverse_edit"](k,alternative)
                    after = alternative
                revised = (profile,target,spot,pred,prior,after)
                oracle._INPUTS[ident] = revised
                certificate = oracle._registered(revised)
                row["certificate"] = certificate
                for name in ("check","updated"):
                    if name in row:
                        new = oracle.verdict(ident,certificate,name=="updated")
                        assert new["status"]==row[name]["status"]
                        row[name] = new
                if after is not None and row["updated"]["status"]!="unresolved":
                    assert row["check"]["verified_claim"]!=row["updated"]["verified_claim"]
        assert len(set(oracle._INPUTS.values()))==100
        return view["blinded"](data)[0]
    finally:
        oracle._INPUTS = original

base_truth = controls["full_truth"](f["tables"],gates)
checks = 0
for role,group in witnesses.items():
    for label,item in group.items():
        k = item["setting"]
        alt = tuplify(item["table"])
        fresh = rendered(k,alt)
        assert fresh["questions"]==f["packet"]["questions"]
        rows = fresh["records"]
        assert rows.keys()==records.keys()
        changed = {i for i in records if records[i]!=rows[i]}
        assert changed==({label} if role=="necessity" else set()),(role,label,changed)
        if changed:
            only = next(iter(changed))
            diff = {field for field in records[only] if records[only][field]!=rows[only][field]}
            assert diff in ({"claim"},{"diagnostic"})
        tables = {**f["tables"],k:alt}
        full = {**base_truth,**controls["full_truth"](tables,gates,k[0])}
        solved = e["solve"](e["parse"](rows))
        for q,code in lookup.items():
            if key[q]["answer"] is not None:
                assert str(full[code])==solved[q]["answer"]
                checks += 1
        if role=="gaps":
            assert str(full[lookup[label]])==item["alternate"]
            assert str(base_truth[lookup[label]])==item["baseline"]
        else:
            assert {q:x["answer"] for q,x in solved.items() if x!=key[q]}==item["affected"]
assert checks==(63+16)*48
print("Rendered 79 complete alternatives and cross-checked",checks,"supported answers plus 16 gaps")
print("Process CPU through cross-replay",f"{time.process_time():.6f}")
