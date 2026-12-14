"""Independent check for the fixed X-HarnessBench evidence archive. Run with python3 -IBS.
Read JSON and text only. Never run submitted code. Abort if any observed session differs
from the successful-delivery pattern here. This is a verifier of one specific archive.
"""
import gzip, json, re, sys
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

if not __debug__:
    raise SystemExit("Run without -O")
app = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("evaluation/recall/application")
def raw(name): return (app / name).read_bytes()
def hexsum(x): return sha256(x if isinstance(x, bytes) else x.encode()).hexdigest()
def encode(x): return json.dumps(x, separators=(",", ":"), sort_keys=True, ensure_ascii=False)
def distinct(fields):
    assert len(dict(fields)) == len(fields)
    return dict(fields)
def parse(data): return json.loads(data, object_pairs_hook=distinct, parse_constant=lambda _: 1/0)
def load(p): return parse(gzip.decompress(raw(p)) if p.endswith(".gz") else raw(p))
def measurement(p): return load("measurements/"+p)
def words(s): return set(re.findall(r"[^\W_]+", s.casefold()))
def labels(ids, salt, prefix):
    return {k:f"{prefix}{n:02}" for n,k in enumerate(sorted(ids, key=lambda k:hexsum(f"{salt}/{prefix}/{k}")),1)}

assert hexsum(raw("sealed.sha256")) == "d7aa0e9a03d15e5b2af3e931e1309c6b746c418bc79d5ee8d8b5992c5d39d0cf"
assert hexsum(raw("freeze.json")) == "cca63964a523f025fedadd37e491329db298de4a74e221f5b76f32782e0eccab"
assert hexsum(raw("capacity.md")) == "a526755d28df11d77449e30e628069a0771663ba74a1d5b8662bff6da92907c1"
for manifest in ("sealed.sha256","reader.sha256","commitment.sha256","cases/SHA256SUMS"):
    for row in raw(manifest).decode().splitlines():
        digest, name = row.split("  ")
        assert hexsum(raw(("cases/" if manifest.startswith("cases/") else "")+name)) == digest
freeze = load("freeze.json")
assert all(hexsum(raw(f))==h for f,h in freeze["instrument"].items())
seed = sha256(raw("protocol.md")).digest()
assert seed.hex()=="915fa38b92d84f57c56b36da9cd8907ae168f2730e03df7fe1124cf6111c06ac"
def permute(values, tag):
    return sorted(values, key=lambda v: hexsum(seed+encode([tag,v]).encode()))

bank = load("cases/catalogue.json")
questions = {q["id"]:q for q in bank["questions"]}
prompt = {q:{k:v[k] for k in ("objective","note") if k in v} for q,v in questions.items()}
sources = {}
for run in bank["runs"]:
    if run["share"] is not True: continue
    for a in run["attempts"]:
        c = a.get("updated",a["check"])
        s = dict(title=run["objective"], reassessed="updated" in a, status=c["status"])
        if c["status"]=="unresolved": s.update(diagnostic=c["detail"])
        else: s.update(claim=c["verified_claim"])
        if c["status"]=="conditional": s.update(assumptions=c["assumptions"],detail=c["detail"])
        sources[a["id"]] = s
assert len(sources)==80 and len(questions)==64
salt = "x-factor/application/second-reader/1"
rq,rs = labels(questions,salt,"Q"), labels(sources,salt,"R")
assert load("review/evidence.json")==dict(questions={rq[q]:v for q,v in prompt.items()},records={rs[r]:v for r,v in sources.items()})
reader = load("review/predictions.json")
stress = load("review/interpretations/sensitivity.json")
assert all(rq[k]==n for n,k in stress["original_question_ids"].items())
keys = {"author":{q:(v["answer"],set(v["targets"])) for q,v in questions.items()},
        "reader":{q:(reader[n]["answer"],{k for k,v in rs.items() if v in reader[n]["targets"]}) for q,n in rq.items()}}
assert set(reader)==set(rq.values())
assert all(len(keys["reader"][q][1])==len(reader[n]["targets"]) for q,n in rq.items())
for t,x in stress["variants"].items():
    changes = x["replace_for_this_sensitivity_only"]
    assert all(v=={"answer":None,"targets":[]} for v in changes.values())
    keys[t]={q:((None,set()) if rq[q] in changes else v) for q,v in keys["author"].items()}
for key in keys.values():
    for n,r in key.values():
        assert (n is None)==(not r) and (not r or str(Fraction(n))==n) and r<=sources.keys()
assert sum(n is None for n,r in keys["author"].values())==16

arms = ["direct","frozen","automatic","browse","somem","automem"]
field = {q:v["domain"] for q,v in questions.items()}
bins = [[] for _ in range(8)]
for discipline in set(field.values()):
    ids = permute([q for q in field if field[q]==discipline],"groups")
    assert len(ids)==16
    for j,q in enumerate(ids): bins[j//2].append(q)
slots = permute([(i,a) for i in range(8) for a in arms],"slots")
order = measurement("order.json")
assert len(order)==96 and hexsum(encode(order))==freeze["order"]
for i, (session,m) in enumerate(slots + slots[::-1]):
    b = i//48
    assert order[i]==dict(method=m,session=session,block=b,questions=permute(bins[session],"within")[::1-2*b])
records = gzip.decompress(raw("measurements/runs.jsonl.gz")).splitlines(keepends=True)
closed = measurement("closed.json")
assert len(records)==len(closed)==len(freeze["slots"])==96
assert closed.keys()==freeze["slots"].keys()
rows = [parse(line) for line in records]
assert all(rows[i]["start"]<rows[i+1]["start"] for i in range(95))

def document(label, record):
    state=record["status"]+(", reassessed" if record["reassessed"] else "")
    value=record.get("claim",record.get("diagnostic"))
    parts=[f"{label} | {record['title']}",f"{state} | {value}"]
    if "assumptions" in record:
        parts += [record["detail"],"Assumptions "+encode(record["assumptions"])]
    return "\n".join(parts)+"\n"

prices,public = measurement("prices.json"),measurement("public.json")
external,repeat = measurement("external.json"),measurement("repeat.json")
blocks, flags, ranked = [],{},[]
for b,tag in enumerate(["first","second"]):
    salt=seed.hex()+str(b)
    qname,rname=labels(questions,salt,"X"),labels(sources,salt,"R")
    inv={v:k for k,v in rname.items()}
    listing=permute(sources,"desk-order")[::1-2*b]
    p=public[b]
    assert p==dict(records={rname[r]:v for r,v in sources.items()},questions={qname[q]:v for q,v in prompt.items()},order=[rname[r] for r in listing])
    lines={k:document(k,v) for k,v in p["records"].items()}
    assert prices[b].keys()==inv.keys()
    assert all(hexsum(v)==prices[b][k][1] and prices[b][k][0]>0 for k,v in lines.items())
    inventory=defaultdict(list)
    for k in p["order"]: inventory[p["records"][k]["title"]].append(k)
    assert len(inventory)==16 and set(map(len,inventory.values()))=={5}
    index="\n".join(" ".join(ids)+" | "+title for title,ids in inventory.items())
    searchable={k:words(v[len(k):]) for k,v in lines.items()}
    engine=measurement(tag+".json.gz")
    ledger=sorted(bank["runs"],key=lambda r:hexsum("desk/"+r["id"]),reverse=bool(b))
    assert engine["order"]==[a["id"] for run in ledger if run["share"] for a in run["attempts"]]
    allranks={m:dict(zip(questions,v,strict=True)) for m,v in engine["ranks"].items()}
    for arm in ("automatic","frozen"):
        issues=[]
        for qn,(q,packet) in enumerate(zip(questions,engine[arm],strict=True)):
            assert len(packet)==len(allranks[arm][q])
            for j,(r,item) in enumerate(zip(allranks[arm][q],packet)):
                run=ledger[int(item["record"][5:])]
                assert run["share"] and run["attempts"][item["attempt"]-1]["id"]==r
                s=sources[r]
                assert s["title"]==item["objective"] and s["status"]==item["evidence"]["historical_status"]
                assert s.get("claim",s.get("diagnostic"))==item["prior_claim"]
                assert s.get("assumptions")==item["evidence"].get("assumptions") and s.get("detail")==item["evidence"].get("recorded_detail")
                if s["reassessed"] and "recheck" not in item:
                    issues.append([qn,j,["missing_recheck","missing_request_id"],False])
                    assert arm=="frozen" and "request_id" not in item
                else:
                    assert s["reassessed"]==("recheck" in item) and item.get("request_id",r)==r
        assert engine["flags"][arm]==issues
        flags[f"{tag}-{arm}"]=len(issues)
    for m in ("somem","automem"):
        ranks=external[b][m]["ranks"]
        assert ranks==repeat[b][m]["ranks"] and set(ranks)==set(qname.values())
        allranks[m]={q:[inv[k] for k in ranks[qname[q]]] for q in questions}
    allranks["direct"]={q:[] for q in questions}
    for m in arms:
        assert all(len(v)==len(set(v)) and set(v)<=sources.keys() for v in allranks[m].values())
    # Two simple baselines. Break ties in the displayed inventory's underlying order.
    for k in ("title","overlap"):
        table={r:words(sources[r]["title"]) if k=="title" else searchable[rname[r]] for r in sources}
        allranks[k]={q:sorted(listing,key=lambda r:-len(words(" ".join(prompt[q].values()))&table[r])) for q in questions}
    ranked.append(allranks)
    blocks.append((inv,rname,index,lines,searchable))

def opening(queries,index):
    parts=[raw("guide.txt").decode().rstrip(),"","Questions"]
    for k,v in queries.items():
        parts.append(k+" | "+v["objective"])
        if v.get("note"): parts.append("Return note | "+v["note"])
    return "\n".join(parts+["","Shared investigations",index,""])

def request(cmd, body, e, inventory, hints, searchable, lines, price, budget):
    verb,*args=cmd
    if verb=="start": return inventory,[],0
    if verb=="finish": return "Submission received.\n",[],0
    if verb=="calc": return "Python exit 0\n"+e["python"]["text"]+"\n",[],0
    if verb=="open": targets=args
    else:
        assert verb in ("suggest","find")
        amount=int(args[1]) if len(args)>1 else 2
        skip=int(args[2]) if len(args)>2 else 0
        assert len(args)<=3 and 1<=amount<=8 and 0<=skip<=99
        if verb=="suggest": hits=hints[args[0]]
        else:
            wanted=words(args[0])
            assert wanted
            hits=[r for r in searchable if wanted<=searchable[r]]
        targets=hits[skip:skip+amount]
    cost,selected=0,[]
    for r in targets:
        if cost+price[r][0]>budget: break
        cost+=price[r][0]
        selected.append(r)
    text="".join(lines[r] for r in selected)
    return text or "No deliverable records for this request and remaining allowance.\n",selected,cost

cases,expenses={},[]
for i,(spec,r) in enumerate(zip(order,rows)):
    slot=hexsum(seed+f"desk/{i}".encode())[:16]
    assert slot==r["slot"] and closed[slot]==hexsum(records[i])
    assert r["observer"]==freeze["instrument"]["observe.py"] and r["client"]==freeze["instrument"]["ask.py"]
    assert r["terminal"]=="received" and r["allowance_ns"]==360_000_000_000
    b,m=spec["block"],spec["method"]
    inv,names,index,lines,searchable=blocks[b]
    ids={f"Q{j}":q for j,q in enumerate(spec["questions"],1)}
    queries={k:prompt[q] for k,q in ids.items()}
    hints={k:[names[x] for x in ranked[b][m][q]] for k,q in ids.items()}
    desk=encode(dict(questions=queries,order=public[b]["order"],records=public[b]["records"],costs=prices[b],suggestions=hints))
    assert hexsum(desk)==r["input"] and hexsum(desk+"\n")==freeze["slots"][slot]
    brief=opening(queries,index)
    # Preserve hash-shuffled order for literal search, independent of JSON key order.
    searchable={x:searchable[x] for x in public[b]["order"]}
    delivered,suggested,other,asked=set(),set(),set(),set()
    cost=Counter(observer_ns=r["observer_cpu"],elapsed_ns=r["elapsed"],setup_ns=r["setup_ns"],sessions=1)
    prev=0
    for j,e in enumerate(r["events"]):
        cmd,body=e["request"]
        verb=cmd[0]
        assert (j==0)==(verb=="start") and (j==len(r["events"])-1)==(verb=="finish")
        assert 0<len(cmd)<=9 and sum(len(a.encode())+1 for a in cmd)+len(body.encode())<=8192
        assert not body or cmd in (["calc"],["finish"])
        assert hexsum(encode(e["request"]))==e["request_sha256"]
        assert prev<=e["at"]<=e["stamp"]<=e["offered"]<=e["sent"]<360_000_000_000
        prev=e["sent"]
        cost[verb]+=1
        cost["commands"]+=1
        cost["wire_request_bytes"]+=len(encode(e["request"]).encode())
        if verb=="calc":
            assert e["python"]["status"]==0
            cost["child_us"]+=round(e["python"]["cpu"]*1e6)
            assert 0<=cost["child_us"]<=30_000_000
            cost["calculation_input_bytes"]+=len(body.encode())
            cost["calculation_output_bytes"]+=len(e["python"]["text"].encode())
        if verb=="finish":
            replies=parse(body)
            assert isinstance(replies,dict) and replies.keys()==ids.keys()
            cost["answer_bytes"]+=len(body.encode())
        if verb=="suggest": asked.add(ids[cmd[1]])
        text,refs,charge=request(cmd,body,e,brief,hints,searchable,lines,prices[b],2048-cost["tokens"])
        assert (refs,charge)==(e["sources"],e["charge"])
        cost["tokens"]+=charge
        left=2048-cost["tokens"]
        receipt=f"[remaining {360-e['stamp']/1e9:.2f}s | {left} evidence tokens | {30-cost['child_us']/1e6:.3f} child CPU s]\n"
        reply=(receipt+text).encode()
        assert len(reply)==e["bytes"] and hexsum(reply)==e["sha256"] and e["ack"]=="ok "+hexsum(reply)
        cost["reply_bytes"]+=len(reply)
        if refs:
            cost["evidence_bytes"]+=len(text.encode())
            cost["deliveries"]+=len(refs)
        elif verb=="start": cost["brief_bytes"]+=len(text.encode())
        else: cost["other_body_bytes"]+=len(text.encode())
        if verb=="suggest":
            cost["suggest_tokens"]+=charge
            cost["suggest_hits"]+=int(bool(refs))
        for x in refs:
            if inv[x] in delivered: cost["repeat_tokens"]+=prices[b][x][0]
            delivered.add(inv[x])
            (suggested if verb=="suggest" else other).add(inv[x])
    assert prev<=r["elapsed"]
    cost.update(ack_ns=prev,unique=len(delivered),used=int(bool(asked)),any_hit=int(bool(suggested)),asked=len(asked),
                new_from_suggest=len(suggested-other))
    expenses.append(cost)
    for k,q in ids.items():
        answer=replies[k]
        if answer is not None:
            assert type(answer) is list and 2<=len(answer)<=4 and all(type(x) is str for x in answer)
            assert re.fullmatch(r"-?[0-9]{1,120}(/[1-9][0-9]{0,119})?",answer[0]) and str(Fraction(answer[0]))==answer[0]
            assert len(set(answer[1:]))==len(answer)-1
        assert (m,b,q) not in cases
        cases[m,b,q]=(i,answer[0] if answer else None,{inv[k] for k in answer[1:]} if answer else set(),delivered,other,asked)
assert len(cases)==768 and rows[52]["slot"]=="1f4e1dd35d1337e8" and order[52]["method"]=="automatic"

def grade(key,fail=None):
    scores={}
    for index,(i,x,refs,delivered,other,asked) in cases.items():
        m,b,q=index
        n,wants=key[q]
        ok=i!=fail
        supported=n is not None
        available=ok and wants<=delivered
        full=ok and n==x and wants==refs and refs<=delivered
        scores[index]=Counter(items=1,eligible=supported,full=full,positive=full and supported,null=full and not supported,
            number=ok and n==x,number_supported=ok and n==x and supported,exact_set=ok and wants==refs,
            exact_supported=ok and wants==refs and supported,available=available and supported,
            undelivered=ok and not refs<=delivered,bad_number=ok and supported and x is not None and x!=n,
            absent=ok and supported and x is None,overclaim=ok and not supported and x is not None,
            exact_except_delivery=ok and n==x and refs==wants and not refs<=delivered,
            supported_needing_suggestion=full and not wants<=other,asked_and_correct=full and q in asked,
            asked_positive=full and supported and q in asked,
            asked_available=available and supported and q in asked)
    return scores

def total(xs):
    c=Counter()
    for x in xs: c.update(x)
    return dict(c)
def pair(scores,arm="browse",against="automatic",predicate=lambda b,q:True,metric="full"):
    result=[0,0,0]
    for b in range(2):
        for q in questions:
            if predicate(b,q):
                delta=scores[arm,b,q][metric]-scores[against,b,q][metric]
                result[1-delta]+=1
    return result
def summary(scores,subset=lambda b,q:True):
    return {m:total(v for (a,b,q),v in scores.items() if a==m and subset(b,q)) for m in arms}
def armcosts(fail=None):
    return {m:total(c if i!=fail else dict(sessions=1,elapsed_ns=360_000_000_000,ack_ns=360_000_000_000,
                    tokens=2048,child_us=30_000_000) for i,c in enumerate(expenses) if order[i]["method"]==m) for m in arms}
def prefer(totals,cost):
    a,b=totals["browse"],totals["automatic"]
    return (a["full"]>b["full"]>0 and a["positive"]>=b["positive"] and a["null"]>=b["null"] and
            cost["browse"]["tokens"]*b["full"]<=cost["automatic"]["tokens"]*a["full"])
out=dict(key_differences=[rq[q] for q in questions if keys["reader"][q]!=keys["author"][q]],receipt_omissions=flags,
         costs=armcosts(),desk53=expenses[52],grades={},strata={},sensitivity={},conditional_costs={},paired={})
primary=grade(keys["author"])
for name,key in keys.items():
    scores=grade(key)
    totals=summary(scores)
    out["grades"][name]=dict(totals=totals,pair=pair(scores),prefer=prefer(totals,out["costs"]))
    revised=grade(key,52)
    out["sensitivity"][name]=dict(automatic=summary(revised)["automatic"],pair=pair(revised),prefer=prefer(summary(revised),armcosts(52)))
for title,pred in ([("first",lambda b,q:b==0),("second",lambda b,q:b==1),("notes",lambda b,q:"note" in prompt[q]),
                   ("no_notes",lambda b,q:"note" not in prompt[q]),("supported",lambda b,q:bool(questions[q]["targets"]))]
                 +[(f,lambda b,q,f=f:field[q]==f) for f in sorted(set(field.values()))]):
    totals=summary(primary,pred)
    out["strata"][title]=dict(by_arm=totals,paired={m:pair(primary,"browse",m,pred) for m in arms},prefer_whole_cost=prefer(totals,out["costs"]))
for m in arms:
    out["paired"][m]={k:pair(primary,"browse",m,metric=k) for k in ("full","positive","null","available","number","exact_set")}
    full=out["grades"]["author"]["totals"][m]["full"]
    c=out["costs"][m]
    out["conditional_costs"][m]=dict(tokens=c["tokens"]/full,calc_cpu_s=c["child_us"]/1e6/full,elapsed_s=c["elapsed_ns"]/1e9/full,ack_s=c["ack_ns"]/1e9/full)
out["failure_costs"]=armcosts(52)["automatic"]
out["scheduled_differences"]=[dict(index=i,session=order[i]["session"],block=b,question=rq[q],arm=m,answer=x,
        full=bool(primary[m,b,q]["full"]),exact_set=bool(primary[m,b,q]["exact_set"]),available=bool(primary[m,b,q]["available"]))
    for (m,b,q),(i,x,*_) in cases.items() if not primary[m,b,q]["full"]]
out["paired_by_session"]={f"{b+1}-{j+1}":pair(primary,predicate=lambda k,q:k==b and q in bins[j]) for b in range(2) for j in range(8)}
print(json.dumps(out,sort_keys=True,indent=2))

