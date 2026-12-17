"""Synthetic, in-memory unit checks on the candidate instrument. No open desk.
The full engine, external indexes, real prices and participant outputs are out of scope.
"""
from collections import Counter
from functools import lru_cache
from types import ModuleType, SimpleNamespace
import ast
import json
from pathlib import Path
import re
import sys
from bank import A,APP,B,Q,h,read,module


def create(app,allowance):
    # Preserve exact transformations. Only the original instrument files in
    # freeze.json are authorized here, so don't invoke the transitive file reader.
    maker=module(Q/"instrument.py","candidate")
    texts={name:(APP/name).read_text() for name in app}
    assert maker.BASE==h((APP/"freeze.json").read_bytes())
    maker.base=lambda:texts.copy()
    out=maker.sources(allowance)
    assert len(out)==19 and all(texts[name]==out[name] for name in maker.COPY)
    for name,value in out.items():
        if name.endswith(".py"):
            compile(value,name,"exec")
    assert out["protocol.md"]==(Q/"protocol.md").read_text()
    assert out["reader.sha256"]==(Q/"reader.sha256").read_text()
    assert out["commitment.sha256"]==(Q/"commitment.sha256").read_text()
    assert f"{allowance:,} evidence tokens" in out["guide.txt"]
    assert "  find " in out["guide.txt"] and "find" not in out["only.txt"]
    assert "suggest Q2 1 2" in out["only.txt"]
    assert "87d45a2acb73c170aa70d2e3e39dcf9f245c5106" in out["ledger.py"]
    assert 'methods = ("somem",)' in out["external.py"]
    return out


class Texts:
    def __init__(self,files):
        self.files=files
    def __truediv__(self,name):
        return SimpleNamespace(read_text=lambda:self.files[name],read_bytes=lambda:self.files[name].encode())


def instantiate(files):
    # No main routines are called. Map only the inspected local imports.
    out={}
    path=sys.path[:]
    try:
        for name in ("assignment", "view", "supply", "desk", "observe", "score"):
            assert name not in sys.modules
            mod=ModuleType(name)
            out[name]=sys.modules[name]=mod
            mod.__file__=str(Q/(name+".py"))
            exec(compile(files[name+".py"],mod.__file__,"exec"),mod.__dict__)
        out["desk"].HERE=Texts(files)
        out["score"].HERE=Texts(files)
    finally:
        for name in out:
            sys.modules.pop(name,None)
        sys.path[:]=path
    return SimpleNamespace(**out)


def ledger_scope(files,cat,oracle):
    # Use just the two pure transformations with a memory-only sink.
    tree=ast.parse(files["ledger.py"])
    tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {"restricted","inputs"}]
    def require(a,b):
        assert a,b
    context={"ast":ast,"require":require,"digest":h}
    exec(compile(tree,"ledger.py","exec"),context)
    class Sink:
        def mkdir(self):
            pass
        def __truediv__(self,name):
            assert name=="oracle.py"
            return self
        def write_text(self,t):
            self.out=t
    keep={a["id"] for r in cat["runs"] if r["share"] for a in r["attempts"]}
    dst=Sink()
    context["restricted"](A,dst,keep)
    limited=ModuleType("limited")
    exec(compile(dst.out,"limited","exec"),limited.__dict__)
    assert set(limited._INPUTS)==keep
    assert set(limited._PROFILES)=={oracle._INPUTS[k][0] for k in keep}
    assert all(k not in dst.out for k in set(oracle._INPUTS)-keep)
    assert all(k not in dst.out for k in set(oracle._PROFILES)-set(limited._PROFILES))
    for r in cat["runs"]:
        if r["share"]:
            for a in r["attempts"]:
                for flag in (False,True):
                    c=a.get("updated",a["check"]) if flag else a["check"]
                    assert limited.verdict(a["id"],a["certificate"],flag)==c
    orders=[]
    for reverse in (False,True):
        whole=context["inputs"](cat,reverse,False)
        part=context["inputs"](cat,reverse,True)
        assert all(set(q)=={"id","objective","note"} for q in whole["questions"])
        assert [r for r in whole["runs"] if r["share"]]==part["runs"]
        orders.append([a["id"] for r in part["runs"] for a in r["attempts"]])
    assert set(orders[0])==set(orders[1])==keep
    assert orders[1]==sum([orders[0][i:i+5] for i in range(75,-1,-5)],[])
    return orders


def words(r):
    # Independent field-based token extraction, excluding the display label.
    bits=[r["title"],r["status"],r.get("claim",r.get("diagnostic"))]
    if r["reassessed"]:
        bits.append("reassessed")
    if "assumptions" in r:
        bits += [r["detail"],*r["assumptions"].keys(),*r["assumptions"].values()]
    return set("".join(ch if ch.isalnum() else " " for ch in " ".join(bits).casefold()).split())


def neutral_fixture(mod,cat,orders):
    supply,assignment=mod.supply,mod.assignment
    # Uninformative synthetic lists and arbitrary equal unit costs exercise dispatch
    # and metering. These are intentionally unrelated to actual recommendations.
    folder=Path("memory")
    fixture={}
    for i,name in enumerate(("first","second")):
        ranks={method:[orders[i][offset:offset+3] for _ in cat["questions"]]
               for offset,method in enumerate(("browse","automatic","frozen"))}
        fixture[folder/(name+".json.gz")]=dict(order=orders[i],ranks=ranks)
    supply.read=lambda path: fixture[path]
    public,other=supply.material(cat,folder)
    fixture[folder/"public.json"]=public
    fixture[folder/"prices.json"]=[{ref:[100,h(supply.line(ref,item).encode())]
                                     for ref,item in block["records"].items()} for block in public]
    fixture[folder/"external.json"]=[{"somem":{"ranks":{i:block["order"][3:6] for i in block["questions"]}}} for block in public]
    groups={q["id"]:q["domain"] for q in cat["questions"]}
    supply.plan=lambda data:assignment.assign({q["id"]:q["domain"] for q in data["questions"]})
    fixture[folder/"order.json"]=assignment.assign(groups)
    assert assignment.assign(dict(reversed(list(groups.items()))))==assignment.assign(groups)
    prepared=supply.assemble(cat,folder)
    assert len(prepared[0])==96
    for b in (0,1):
        for method in assignment.METHODS:
            combined=[i for row in prepared[0] if row["method"]==method and row["block"]==b for i in row["questions"]]
            assert len(combined)==64 and set(combined)==set(groups)
    return prepared


def vocabulary(mod,case,limited):
    desk=mod.desk
    tokens={r:words(item) for r,item in case["records"].items()}
    terms=set.union(*tokens.values()) | {"assumptions","absentnonce"}
    # Only reuse pure tokenizations of this fixed display.
    original=desk.words
    desk.words=lru_cache(maxsize=4096)(original)
    for t in sorted(terms):
        got=[r for i in range(0,8+sum(t in group for group in tokens.values()),8) for r in desk.selection(case,["find",t,"8",str(i)])]
        expected=[r for r in case["order"] if t in tokens[r]]
        assert expected==got
        assert desk.selection(limited,["find",t]) is None
    # Pair probes, case folding and separators. Full queries use set containment.
    probes=set()
    for group in tokens.values():
        t=sorted(group)
        probes.add(f"{t[0].upper()}_{t[-1]}")
        probes.add(f"{t[len(t)//3]} {t[len(t)*2//3]}")
    for t in probes:
        query=set(re.findall(r"[^\W_]+",t.casefold()))
        assert desk.selection(case,["find",t,"8"])==[r for r in case["order"] if query<=tokens[r]][:8]
    desk.words=original
    return len(terms),len(probes)


def checks(app,cat,oracle,qmap,rmap):
    files=create(app,1536)
    bigger=create(app,1664)
    assert {k for k in files if files[k]!=bigger[k]}=={"controls.py","guide.txt","only.txt","desk.py"}
    mod=instantiate(files)
    assignment,desk,supply,score=mod.assignment,mod.desk,mod.supply,mod.score
    assert assignment.METHODS==("direct","frozen","automatic","browse","somem","only")
    assert assignment.SEED.hex()==h((Q/"protocol.md").read_bytes())
    assert (desk.WALL,desk.CPU,desk.TOKENS)==(360,30,1536)
    orders=ledger_scope(files,cat,oracle)
    prepared=neutral_fixture(mod,cat,orders)
    schedule,public,maps,prices=prepared
    author,second=score.keys(cat,(B/"reader/predictions.json").read_bytes())
    assert author==second
    vals={q["id"]:q for q in cat["questions"]}
    assert len(schedule)==96
    deskmap={}
    replay={}
    for i,row in enumerate(schedule):
        pair=schedule[-i-1]
        assert row["block"]!=pair["block"] and row["method"]==pair["method"]
        assert row["session"]==pair["session"] and row["questions"]==pair["questions"][::-1]
        assert sorted(Counter(vals[k]["domain"] for k in row["questions"]).values())==[2,2,2,2]
        case=supply.slot(prepared,i)
        group=row["block"],row["session"]
        deskmap.setdefault(group,{})[row["method"]]=case
        assert case["literal"]==(row["method"]!="only")
        base={k:v for k,v in case.items() if k not in ("suggestions","literal")}
        assert base==replay.setdefault(group,base)
        assert set(case)=={"questions","records","order","costs","suggestions","literal"}
        assert len(case["records"])==80
        assert all(set(item)=={"objective","note"} for item in case["questions"].values())
        assert all("answer" not in item and "targets" not in item for item in case["records"].values())
        expected=score.expected(case,row,maps[row["block"]]["records"],author)
        assert expected==score.expected(case,row,maps[row["block"]]["records"],second)
        assert len(expected)==8
    assert len(deskmap)==16
    for group,methods in deskmap.items():
        a,b=methods["browse"],methods["only"]
        assert a["suggestions"]==b["suggestions"]
        assert not any(methods["direct"]["suggestions"].values())
        assert desk.opening(a).split("\nQuestions\n",1)[1]==desk.opening(b).split("\nQuestions\n",1)[1]
        for label in a["questions"]:
            assert desk.provide(a,["suggest",label],500)==desk.provide(b,["suggest",label],500)
        for c in (a,b):
            x,y=c["order"][:2]
            assert desk.provide(c,["open",x,x,y],250)[1:]==([x,x],200)
            assert desk.provide(c,["open",y],99)[1:]==([],0)
    probes=[]
    titles=[]
    inv=[]
    for block in (0,1):
        a,b=deskmap[block,0]["browse"],deskmap[block,0]["only"]
        probes.append(vocabulary(mod,a,b))
        perm={v:k for k,v in maps[block]["records"].items()}
        titles.append([a["records"][ref]["title"] for ref in a["order"]])
        inv.append([perm[ref] for ref in a["order"]])
    assert inv[0]==inv[1][::-1]
    titlelist=[list(dict.fromkeys(t)) for t in titles]
    for title in titlelist[0]:
        pair=[[ref for ref,t in zip(seq,head,strict=True) if t==title] for seq,head in zip(inv,titles,strict=True)]
        assert pair[0]==pair[1][::-1]
    assert len(titlelist[0])==len(titlelist[1])==16
    visible_titles=[]
    for block in (0,1):
        sampled=deskmap[block,0]["browse"]
        display=desk.opening(sampled).split("Shared investigations\n",1)[1].splitlines()
        names=[k.split(" | ",1)[1] for k in display]
        assert names==titlelist[block]
        visible_titles.append(names)
        for line,title in zip(display,names,strict=True):
            assert line.split(" | ",1)[0].split()==[r for r in sampled["order"] if sampled["records"][r]["title"]==title]
    assert visible_titles[0]!=visible_titles[1][::-1]
    repeated=sum(v==maps[1]["records"][k] for k,v in maps[0]["records"].items())
    # Positive counts accompanied by authentic line hashes are accepted here.
    # Real token pricing and its seal must be checked by the outer experiment.
    changed=[{k:list(v) for k,v in p.items()} for p in prices]
    changed[0][next(iter(changed[0]))][0]+=1
    supply.check_prices(public,changed)
    # Synthetic grading sanity with a supported answer and an absence only.
    correct={"Q1":["3/5","R01","R02"],"Q2":None}
    swapped={"Q1":["3/5","R02","R01"],"Q2":None}
    assert all(x["correct"] for x in score.grade(correct,swapped,{"R01","R02"}).values())
    assert not score.grade(correct,swapped,{"R01"})["Q1"]["correct"]
    assert not any(x["correct"] for x in score.grade(correct,None,set()).values())
    assert sum(x["correct"] for x in score.grade(correct,dict.fromkeys(correct),set()).values())==1
    stats=[]
    for n in range(8):
        ids=next(row["questions"] for row in schedule if row["session"]==n and row["block"]==0)
        arms=[vals[k] for k in ids]
        mentions=[t for q in arms for t in q["targets"]]
        stats.append(dict(session=n,unsupported=sum(q["answer"] is None for q in arms),
                          references=len(mentions),distinct=len(set(mentions)),
                          revised=sum(1 for t in mentions if public[0]["records"][maps[0]["records"][t]]["reassessed"]),
                          same_objective=len(arms)-len(set(q["objective"] for q in arms))))
    assert all(s["distinct"]==s["references"] for s in stats)
    assert sum(s["revised"] for s in stats)==15
    return dict(synthetic_slots=len(schedule),words_and_multiterm_tests=probes,
                unchanged_alias_count=repeated,order_reverses=True,
                grouped_titles_reverse=titlelist[0]==titlelist[1][::-1],
                requires_separate_price_check=True,
                schedule_sha256=h(supply.compact(schedule).encode()),
                distinct_source_loads=stats)
