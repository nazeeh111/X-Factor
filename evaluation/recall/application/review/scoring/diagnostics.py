"""Secondary diagnostics for the fixed audit. Recheck the pre-comparison JSON first."""
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import json, runpy

home=Path(__file__).resolve().parent
with redirect_stdout(StringIO()) as output:
    audit=runpy.run_path(str(home/"independent.py"))
assert sha256(output.getvalue().encode()).hexdigest()=="f6a70b906f8e16a7ede1436b19a5eb0c505986692ec52d04d0ff7610df6d6450"
globals().update({k:v for k,v in audit.items() if not k.startswith("_")})
extra={}
expected=keys["author"]
assert all(len(q["targets"])==len(set(q["targets"])) for q in questions.values())
assert all(type(r[k]) is int and r[k]>=0 for r in rows for k in ("elapsed","setup_ns","observer_cpu","start","clock"))
assert all(("python" in e)==(e["request"][0]==["calc"]) and e.get("python",{}).get("cpu",0)>=0 for r in rows for e in r["events"])
times=[(r["start"],r["start"]+r["events"][-1]["sent"]) for r in rows]
end=0
union=0
for a,b in times:
    union+=b-max(a,end) if b>end else 0
    end=max(b,end)
extra["timing"]=dict(first_to_last_ack_s=(end-times[0][0])/1e9,observed_active_union_s=union/1e9,
                 largest_clock_offset_change_s=(max(r["clock"]-r["start"] for r in rows)-min(r["clock"]-r["start"] for r in rows))/1e9,
                 max_concurrent=max(sum(s<=a<e for s,e in times) for a,b in times),
                 aggregate=total(expenses),maxima={k:max(c[k] for c in expenses) for k in ("child_us","elapsed_ns","tokens","commands")})
extra["cost_by_block"]={str(b+1):{a:total(c for j,c in enumerate(expenses) if order[j]["method"]==a and order[j]["block"]==b)
   for a in arms} for b in range(2)}
extra["session_pairs"]={}
for a in arms:
    for b in range(2):
        s=[(i,c) for i,c in enumerate(expenses) if order[i]["method"]==a and order[i]["block"]==b]
        extra["session_pairs"][f"{a}-{b+1}"]={str(order[i]["session"]+1):[c["tokens"],c["ack_ns"],c["child_us"],c["suggest"]] for i,c in s}
extra["prep"]={}
def ns(xs):
    t=total(xs)
    return dict(cpu=sum(v for k,v in t.items() if k=="cpu_ns")/1e9,wall=t.get("wall_ns",0)/1e9)
for tag in ("first","second","public"):
    z=measurement(tag+".cost.json")
    rec={k:{n:u for n,u in v.items() if n!="calls"} for k,v in z.items()}
    for m in ("frozen","automatic","browse"):
        calls=z[m]["calls"]
        rec[m]["first_calls"]=ns(calls[:-64])
        rec[m]["queries"]=ns(calls[-64:])
        rec[m]["calls"]=len(calls)
    extra["prep"][tag]=rec
for tag in ("external","repeat","pilot/external","pilot/repeat"):
    z=measurement(tag+".json")
    shared=raw("measurements/"+tag+".log").decode().splitlines()[0]
    rep={"source_load":ns([dict(zip(("cpu_ns","wall_ns"),map(int,re.findall(r": (\d+)",shared)),strict=True))])}
    for m in ("somem","automem"):
        rep[m]=dict(build=ns([v[m]["build"] for v in z]),lookups=ns([c for v in z for c in v[m]["costs"].values()]))
    extra["prep"][tag]=rep

# Availability of all needed records, each question priced from an empty desk.
def take(b,listing,limit,cap):
    label=blocks[b][1]
    chosen=[]
    for r in listing[:limit]:
        cost=prices[b][label[r]][0]
        if cap<cost: break
        cap-=cost
        chosen.append(r)
    return chosen

extra["availability"]={}
for m in arms+["title","overlap"]:
    checks={}
    for lim in (3,8):
        for cap in (256,512,1024,10**6):
            results=[]
            for b in (0,1):
                offering={q:set(take(b,ranked[b][m][q],lim,cap)) for q in questions}
                results.append(sum(bool(want) and want<=offering[q] for q,(n,want) in expected.items()))
            checks[str(lim)+"-"+str(cap)]=results
    checks["rank_changes_first8"]=sum(ranked[0][m][q][:8]!=ranked[1][m][q][:8] for q in questions)
    extra["availability"][m]=checks

# With no search, document text hidden, the title groups are indistinguishable.
# Use displayed group order for this separate title-only ranking.
titleonly={}
for b in (0,1):
    titles={}
    for r in public[b]["order"]:
        rec=public[b]["records"][r]
        titles.setdefault(rec["title"],[]).append(blocks[b][0][r])
    titleonly[b]={}
    for q in questions:
        inquiry=words(" ".join(prompt[q].values()))
        titleonly[b][q]=sum((titles[t] for t in sorted(titles,key=lambda t:-len(words(t)&inquiry))),[])
extra["title_only"]={str(k):[sum(bool(w) and w<=set(titleonly[b][q][:k]) for q,(n,w) in expected.items()) for b in (0,1)] for k in (1,3,5,8,10,15)}
extra["title_only"]["exact_oracle_size"]=[sum(bool(w) and w==set(titleonly[b][q][:len(w)]) for q,(n,w) in expected.items()) for b in (0,1)]
extra["title_only"]["if_note_then_supported_else_null_classification"]=sum(bool(expected[q][1])==("note" in prompt[q]) for q in questions)
extra["title_only"]["notes"]=sum("note" in v for v in prompt.values())
extra["title_only"]["notes_supported"]=sum(bool(expected[q][1]) and "note" in v for q,v in prompt.items())
extra["title_only"]["no_note_supported"]=sum(bool(expected[q][1]) and "note" not in v for q,v in prompt.items())
extra["title_only"]["whole_bank_all_null_per_block"]=sum(n is None for n,w in expected.values())

# Mechanical replay. Compare what identical requests would expose, without
# attributing future actions after a divergence to any actual investigator.
swaps={}
for origin,alt in [("automatic","browse"),("browse","automatic")]:
    comparison=[]
    for i,spec in enumerate(order):
        if spec["method"]!=origin: continue
        b=spec["block"]
        inv,names,index,lines,searchable=blocks[b]
        searchable={x:searchable[x] for x in public[b]["order"]}
        ids={f"Q{j}":q for j,q in enumerate(spec["questions"],1)}
        hints={k:[names[x] for x in ranked[b][alt][q]] for k,q in ids.items()}
        left,seen,changes=2048,set(),[]
        for event in rows[i]["events"]:
            cmd,body=event["request"]
            if cmd[0] in ("start","finish","calc"):continue
            _,refs,charge=request(cmd,body,event,"",hints,searchable,lines,prices[b],left)
            if refs!=event["sources"]:
                changes.append([cmd,event["sources"],refs])
            left-=charge
            seen.update(inv[x] for x in refs)
        eligible=0
        changed=[]
        for q in spec["questions"]:
            _,answer,refs,*_=cases[origin,b,q]
            if (answer,refs)==expected[q] and refs<=seen: eligible+=1
            if refs!=expected[q][1] or not refs<=seen: changed.append(rq[q])
        comparison.append(dict(desk=i+1,session=spec["session"]+1,block=b+1,suggestions=expenses[i]["suggest"],same=not changes,
                               first_change=changes[:1],fixed_full=eligible,exceptions=changed,tokens=2048-left))
    swaps[origin]=comparison
extra["swaps"]=swaps

# Static post hoc restrictions and test of the one-question discrepancy.
miss=order[0]["questions"][7]
assert rq[miss]=="Q35" and expected[miss][0]=="5"
extra["miss"]={}
for b in (0,1):
    extra["miss"][str(b+1)]={m:[blocks[b][1][r] for r in ranked[b][m][miss]] for m in ("automatic","browse")}
extra["miss"]["unspent"]=2048-expenses[0]["tokens"]
extra["miss"]["last_open"]={x:prices[0][x][0] for x in rows[0]["events"][-2]["request"][0][1:]}
extra["miss"]["browse_find"]=[e["request"][0] for e in rows[15]["events"] if "R57" in e["sources"]]
extra["miss"]["first_duplicate_cost"]=expenses[0]["repeat_tokens"]
extra["cost_restrictions"]={}
for m in arms:
    chosen=[s for (a,b,q),s in primary.items() if a==m]
    full=sum(c["full"] for c in chosen)
    cost=out["costs"][m]
    extra["cost_restrictions"][m]=dict(excluding_repeat_tokens=(cost["tokens"]-cost.get("repeat_tokens",0))/full,
        supported_only=cost["tokens"]/sum(c["positive"] for c in chosen),no_note=cost["tokens"]/out["strata"]["no_notes"]["by_arm"][m]["full"],
        charge_2048_every_window=16*2048/full,delete_suggestion_only_credits=full-sum(c["supported_needing_suggestion"] for c in chosen))
extra["break_even"]=dict(max_browse_tokens=29422*128//127,min_automatic_tokens=(30100*127+127)//128)
extra["conditional_if_failed"]={k:v for k,v in out["sensitivity"]["author"].items()}
extra["conservative_full_costs"]={k:out["failure_costs"][k]/119 for k in ("tokens","ack_ns","elapsed_ns","child_us")}
# Leave a whole matched desk pair out at a time (diagnostic only).
extra["leave_out"]={}
for b in range(2):
    for j in range(8):
        totals=summary(primary,lambda k,q:k!=b or q not in bins[j])
        costs={m:total(c for i,c in enumerate(expenses) if order[i]["method"]==m and (order[i]["block"]!=b or order[i]["session"]!=j)) for m in arms}
        extra["leave_out"][f"{b+1}-{j+1}"]=dict(prefer=prefer(totals,costs),full_delta=totals["browse"]["full"]-totals["automatic"]["full"],
            tokens_per_full_delta=costs["browse"]["tokens"]/totals["browse"]["full"]-costs["automatic"]["tokens"]/totals["automatic"]["full"])
extra["strictly_identity"]={m:sum(x["same"] for x in v) for m,v in swaps.items()}
extra["no_notes_no_null"]={m:dict(supported=out["strata"]["no_notes"]["by_arm"][m]["positive"],
        all_session_tokens_per_supported=out["costs"][m]["tokens"]/out["strata"]["no_notes"]["by_arm"][m]["positive"]) for m in arms}
extra["opening_inventory_shown"]={m:sum(c["brief_bytes"] for c,spec in zip(expenses,order) if spec["method"]==m) for m in arms}
extra["actual_choices"]={m:total(Counter(queries=1,empty=int(not e["sources"]),tokens=e["charge"],delivered=len(e["sources"])) for i,r in enumerate(rows)
        if order[i]["method"]==m for e in r["events"] if e["request"][0][0]=="suggest") for m in arms}
# Fixed requests at smaller shared evidence caps. No changes to investigator responses.
cheapest={}
for b in (0,1):
    names=blocks[b][1]
    for j,qs in enumerate(bins):
        needed=set().union(*(expected[q][1] for q in qs))
        cheapest[f"{b+1}-{j+1}"]=sum(prices[b][names[r]][0] for r in needed)
extra["minimum_tokens_by_session"]=cheapest
extra["reprice"]={}
for cap in (768,1024,1280,1536,1792,2048):
    d={}
    for m in arms:
        counts=Counter()
        for i,spec in enumerate(order):
            if spec["method"]!=m:continue
            b=spec["block"]
            inv,names,index,lines,searchable=blocks[b]
            searchable={x:searchable[x] for x in public[b]["order"]}
            hints={f"Q{j}":[names[x] for x in ranked[b][m][q]] for j,q in enumerate(spec["questions"],1)}
            left,seen=cap,set()
            for event in rows[i]["events"]:
                cmd,body=event["request"]
                if cmd[0] in ("start","finish","calc"):continue
                _,refs,charge=request(cmd,body,event,"",hints,searchable,lines,prices[b],left)
                left-=charge
                seen.update(inv[x] for x in refs)
            counts["tokens"]+=cap-left
            for q in spec["questions"]:
                _,answer,refs,*_=cases[m,b,q]
                counts["full"]+=int((answer,refs)==expected[q] and refs<=seen)
                counts["available_supported"]+=int(bool(expected[q][1]) and expected[q][1]<=seen)
        d[m]=dict(counts)
    assert cap!=2048 or all(d[m]["tokens"]==out["costs"][m]["tokens"] and d[m]["full"]==out["grades"]["author"]["totals"][m]["full"] for m in arms)
    extra["reprice"][str(cap)]=dict(possible_all=sum(v<=cap for v in cheapest.values()),by_arm=d)
extra["desk53_orig"]=dict(slot=rows[52]["slot"],all_session_correct=sum(primary["automatic",1,q]["full"] for q in order[52]["questions"]),opened_gap_after_all_prior_closures_s=(times[52][0]-max(t[1] for t in times[:52]))/1e9)
extra["conditional_probe"]=dict(
    mechanical_swapped_total={m:sum(x["fixed_full"] for x in v) for m,v in swaps.items()},
    supported_questions=sum(n is not None for n,w in expected.values()),
    distinct_objective_strings=len(set(v["objective"] for v in prompt.values())))
groups=defaultdict(list)
for q,v in prompt.items():groups[v["objective"]].append(q)
extra["duplicate_prompts"]=[dict(aliases=[rq[q] for q in group],nonempty_notes=sum("note" in prompt[q] for q in group),
    answers=len(set(expected[q][0] for q in group)),different_targets=len({frozenset(expected[q][1]) for q in group})) for group in groups.values() if len(group)>1]
visible=encode(public)+raw("guide.txt").decode()
labels_seen=words(visible)
all_ids={q["id"] for q in bank["questions"]}|{r["id"] for r in bank["runs"]}|{a["id"] for r in bank["runs"] for a in r["attempts"]}
assert not all_ids & labels_seen
extra["disclosures"]=dict(labels_exposed=len(all_ids&labels_seen),ids=len(all_ids),shared=len(sources),
       private=sum(len(r["attempts"]) for r in bank["runs"] if not r["share"]),
       reassessed=sum(s["reassessed"] for s in sources.values()),withdrawn=sum(s["reassessed"] and s["status"]=="unresolved" for s in sources.values()))
tests=extra["session_pairs"]
pairs=[(tests["browse-"+b][j],tests["automatic-"+b][j]) for b in ("1","2") for j in tests["browse-"+b]]
extra["paired_cost_direction"]={k:[sum(x[n]<y[n] for x,y in pairs),sum(x[n]==y[n] for x,y in pairs),sum(x[n]>y[n] for x,y in pairs)] for n,k in enumerate(("tokens","seconds","calc_cpu","requests_suggest"))}
print(json.dumps(extra,sort_keys=True,indent=2))

