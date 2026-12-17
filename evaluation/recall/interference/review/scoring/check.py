#!/usr/bin/env python3
"""Independent, stdlib-only audit. Run with python3 -IBS check.py.
The supplied sources and all requests are data. No imports from the packet.
"""
import collections
import copy
import datetime
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import sys
import time
from fractions import Fraction as F

OUTPUT = Path(__file__).resolve().parent
INPUT = OUTPUT.parent / "input"
WALL = 360_000_000_000
BUDGET = 1536
CPU = 30_000_000  # microseconds
ARMS = ["browse", "only", "direct", "automatic", "frozen", "somem"]
NAMES = dict(zip(ARMS, ["Ranked", "Ranking only", "Direct", "Automatic", "Frozen", "SoMem"]))
ORDER_HASH = "4f257ae6089383448448517a97b40766e8f1feb98a6fc2610b1bda14c5b2221c"
PIN = "10265bc9ba226440aa874298adc256221a1d6b29fe56b44af3156afe4aeea9dd"
Counter = collections.Counter
GUIDES = {}
DIGESTS = {}


def check(test, label):
    if not test:
        raise ValueError(label)


def h(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def distinct(pairs):
    value = dict(pairs)
    check(len(value) == len(pairs), "duplicate key")
    return value


def decode(data):
    def bad(_):
        raise ValueError("invalid JSON number")
    return json.loads(data, object_pairs_hook=distinct, parse_constant=bad)


def raw(name):
    p = INPUT / name
    check(p.is_file() and not p.is_symlink(), "missing or linked input")
    data = p.read_bytes()
    DIGESTS[name] = h(data)
    return data


def as_json(name):
    return decode(raw(name + ".json"))


def labels(names, letter, seed="x-factor/application/second-reader/1"):
    perm = sorted(names, key=lambda n: h("/".join((seed, letter, n))))
    return {n: f"{letter}{index:02}" for index, n in enumerate(perm, 1)}


def canonical_line(line):
    obj = decode(line)
    check((canonical(obj) + "\n").encode() == line, "noncanonical line")
    return obj


def verify_lines(slot_lines, run_lines, freeze, closed):
    check(len(slot_lines) == len(run_lines) == len(closed) == len(freeze["slots"]) == 96, "count")
    found, rows = set(), []
    for x, y in zip(slot_lines, run_lines):
        d, r = canonical_line(x), canonical_line(y)
        label = r["slot"]
        check(label not in found and label in closed and label in freeze["slots"], "slot pairing")
        check(h(x) == freeze["slots"][label], "slot digest")
        check(h(y) == closed[label], "closing digest")
        if "input" in r:
            check(h(x[:-1]) == r["input"], "run input")
        found.add(label)
        rows.append((d, r))
    return rows


def project(source):
    """Independently isolate each eligible current reading."""
    questions, records, field, ids = {}, {}, {}, []
    obsolete, hidden = [], []
    for q in source["questions"]:
        ids.append(q["id"])
        questions[q["id"]] = {k:q[k] for k in ("objective","note") if k in q}
        field[q["id"]] = q["domain"]
    for study in source["runs"]:
        ids.append(study["id"])
        for trial in study["attempts"]:
            k = trial["id"]
            ids.append(k)
            if study["share"] is not True:
                hidden.append(study["objective"])
                continue
            changed = "updated" in trial
            if changed:
                prior = trial["check"]
                obsolete.append(prior.get("verified_claim", prior["detail"]))
            state = trial["updated" if changed else "check"]
            obj = dict(title=study["objective"], reassessed=changed, status=state["status"])
            if state["status"] == "unresolved":
                obj["diagnostic"] = state["detail"]
            else:
                check(state["status"] in ("partial","conditional"), "record status")
                obj["claim"] = state["verified_claim"]
                if state["status"] == "conditional":
                    obj.update(assumptions=state["assumptions"], detail=state["detail"])
            records[k] = obj
    check(len(ids) == len(set(ids)) == 184 and len(questions) == 64 and len(records) == 80, "bank")
    qid, rid = labels(questions, "Q"), labels(records, "R")
    pub = dict(questions={qid[k]:v for k,v in questions.items()},
               records={rid[k]:v for k,v in records.items()})
    check(pub == as_json("evidence"), "public projection")
    text = canonical(pub)
    check(all(x not in text for x in ids), "revealed opaque identifier")
    check(all(x not in text for x in hidden), "private title")
    overlaps=[]
    for study in source["runs"]:
        if not study["share"]:
            continue
        for x in study["attempts"]:
            if "updated" not in x:
                continue
            old=x["check"].get("verified_claim",x["check"]["detail"])
            for k,v in pub["records"].items():
                if old in canonical(v):
                    overlaps.append([rid[x["id"]],k])
    return questions, records, field, qid, rid, dict(
        old_to_current_verbatim_overlap=overlaps,
        shared=len(records), private=len(hidden), reassessed=len(obsolete),
        old_statements_also_present_verbatim=sum(x in text for x in obsolete),
        status=Counter(x["status"] for x in records.values()),
        title_multiplicity=Counter(Counter(x["title"] for x in records.values()).values()),
        notes=sum("note" in q for q in questions.values()), private_ids_or_titles_found=0,
        public_projection_matches=True)


def as_key(source, preds, qid, rid):
    a = {qid[q["id"]]:(q["answer"],tuple(sorted(rid[k] for k in q["targets"])))
         for q in source["questions"]}
    b = {k:(p["answer"],tuple(sorted(p["targets"]))) for k,p in preds.items()}
    check(a.keys() == b.keys() and all(p["reason"] for p in preds.values()), "second reading")
    for key in (a,b):
        for ans,refs in key.values():
            check((ans is None and refs == ()) or
                  (ans is not None and str(F(ans)) == ans and 1 <= len(refs) <= 3
                   and len(set(refs)) == len(refs) and set(refs) <= set(rid.values())), "bad key")
    return a,b


def arithmetic():
    """From the public readings. Formula and minimal record IDs per non-null item."""
    rows = {
        1:(22-4,[27]), 2:(abs(F(137,4)-F(431,32)),[25,39]),
        4:(F(227,8)+F(183,16)+F(1101,64),[6,29,26]), 5:(12+10+10,[62,79,70]),
        6:(10*9,[70]), 7:(3+0+1,[15,11,52]), 9:(16*18*10-1,[49,30,58]),
        10:(11+8,[40,8]), 11:(8+11+9,[4,54,73]), 12:(F(892,892+1084+411),[41,32,19]),
        13:(75*15,[21,14]), 14:(55+18+48+18+98+22-12,[80,13,3]),
        15:(abs(28-F(157,6)),[15,11]), 16:(2+4,[16,46]),
        17:(F(3,4)*F(161,4),[61]), 18:(10*10,[79,70]),
        20:(F(200+281+247,6+9+8),[60,33,2]), 21:(F(389,9)-3,[47]),
        22:(8*F(1457,64),[37]), 23:(F(3,4)*49,[77]), 24:(4*(98+11-1)-22+1,[3]),
        25:(28+16,[69]), 26:(86+63,[27,22]), 28:(50+50,[55,75]),
        29:(F(70,3)*6*F(2,1000),[78]), 30:(63+16,[45]), 32:(8*F(431,32),[39]),
        33:(F(70,3)+F(45,2)+F(165,8),[78,48,18]), 34:(F(45,2)*6*F(2,1000),[48]),
        35:((F(309,8)+F(431,32)+F(817,64))/3,[17,39,31]), 36:(1+1,[67,36]),
        37:(15-1,[56]), 38:(F(291,8)-3,[9]), 41:((20-1)*(15-1)*(75-1),[35,14,21]),
        42:(3+1,[76,59]), 44:(71+90,[65,10]), 46:(12-1,[4]),
        48:(4*F(243,16)+7*F(157,4),[53,71]), 49:(49+16+87+20-10,[43,23]),
        51:(F(226+389+291,6+9+8),[44,47,9]), 56:(F(6*46+419,6+9),[51,42]),
        58:((63+8-1)+(86+11-1)+(63+10-1),[45,27,22]),
        59:(28+16+71+20+80+18-12,[69,7,50]), 60:(F(63,63+62+90),[63,68,20]),
        61:(75*74,[21]), 62:(F(3136*590+988*540+1457*440,3136+988+1457),[77,5,37]),
        63:(F(223,8)+F(101,8),[41,1]), 64:(abs(F(389,9)-F(329,8)),[47,24])}
    missing = {
        3:"neck doublets only", 8:"40 µm transposed mask", 19:"belly total beyond failed minimum",
        27:"5 mm cyan power", 31:"25 µm small square", 39:"daylight for tungsten-only pair",
        40:"height at +2 beyond failed tally", 43:"2 mm amber and rose", 45:"5 mm amber alone",
        47:"higher 11/5 at +3", 50:"matte 25 µm full square", 52:"11/9 tile",
        53:"11/7 tile at -2", 54:"base CV and VCV", 55:"35 µm peak for filed orientation",
        57:"vowel belly VC and CVC"}
    check(len(rows)==48 and len(missing)==16 and set(rows)|set(missing)==set(range(1,65)), "coverage")
    key = {f"Q{i:02}":(str(ans),tuple(f"R{r:02}" for r in sorted(refs))) for i,(ans,refs) in rows.items()}
    key.update({f"Q{i:02}":(None,()) for i in missing})
    return key, {f"Q{i:02}":txt for i,txt in missing.items()}


def render(k, row):
    state = row["status"] + (", reassessed" if row["reassessed"] else "")
    text = [k+" | "+row["title"], state+" | "+row.get("claim",row.get("diagnostic"))]
    if "assumptions" in row:
        text += [row["detail"], "Assumptions "+canonical(row["assumptions"])]
    return "\n".join(text)+"\n"


def validate_design(rows, schedule, freeze, bank, keys):
    questions, records, field, qid, rid, _ = bank
    check(len(schedule)==96 and h(canonical(schedule)) == freeze["order"], "schedule")
    check(schedule[48:]==[dict(row,block=1,questions=row["questions"][::-1])
                           for row in schedule[:48][::-1]], "reversal")
    check(Counter((t["block"],t["session"],t["method"]) for t in schedule)==
          Counter(itertools.product(range(2),range(8),ARMS)), "missing arm")
    bases = [rows[i][0] for i in (0,48)]
    check(h(canonical([d["costs"] for d in bases])+"\n")==freeze["prices"], "price digest")
    translations, orders, groups, minima = [], [], {}, [{},{}]
    for b,d in enumerate(bases):
        trans = labels(records, "R", freeze["instrument"]["protocol.md"]+str(b))
        check(d["records"] == {trans[k]:v for k,v in records.items()}, "desk evidence")
        check(sorted(d["order"]) == sorted(d["records"]) == sorted(d["costs"]), "record list")
        translations.append({trans[k]:rid[k] for k in records})
        orders.append([translations[b][k] for k in d["order"]])
        for k,(count,code) in d["costs"].items():
            check(type(count) is int and count>0 and code==h(render(k,d["records"][k])), "record cost")
    check(orders[0] == orders[1][::-1], "title inventory order")
    for (d,_),t in zip(rows,schedule):
        b,g,m = t["block"],t["session"],t["method"]
        check(set(d) == {"literal","questions","order","records","suggestions","costs"}, "desk fields")
        check(all(d[k]==bases[b][k] for k in ("order","records","costs")), "unequal inventories")
        check(d["literal"] is (m!="only"), "literal availability")
        seq = t["questions"]
        check(len(seq)==8 and len(set(seq))==8 and Counter(field[k] for k in seq)==
              Counter({x:2 for x in set(field.values())}), "field mix")
        check(d["questions"]=={f"Q{j}":questions[k] for j,k in enumerate(seq,1)}, "question identity")
        check(d["suggestions"].keys()==d["questions"].keys(), "suggestion keys")
        for lst in d["suggestions"].values():
            check(len(lst)==len(set(lst)) and set(lst)<=d["records"].keys(), "invalid suggestion")
            check(m!="direct" or not lst, "direct suggestion")
        group = groups.setdefault((b,g),{})
        check(not group or d["questions"]==next(iter(group.values()))["questions"], "pairing")
        group[m] = d
        prices = {translations[b][k]:v[0] for k,v in d["costs"].items()}
        for result,key in zip(minima,keys):
            minimum = set().union(*(key[qid[k]][1] for k in seq))
            result[f"{b}/{g}"] = sum(prices[k] for k in minimum)
    for group in groups.values():
        check(dict(group["only"],literal=True)==group["browse"], "ablation difference")
    check(minima==freeze["minimum"], "minimum costs")
    limit = max(max(x.values()) for x in minima)
    allowed = 1536 if limit<=1280 else 128*((limit+256+127)//128)
    check(allowed==freeze["allowance"]==BUDGET, "budget rule")
    for m in ARMS:
        for b in (0,1):
            check(sorted(k for t in schedule if t["method"]==m and t["block"]==b
                         for k in t["questions"])==sorted(qid), "exposure imbalance")
    return translations, dict(minima=minima, maximum=limit, allowance=allowed,
                              reversed_order=True, paired_desk_equality=16, checked_record_prices=160)


def opening(d):
    by_title = {}
    for k in d["order"]:
        by_title.setdefault(d["records"][k]["title"],[]).append(k)
    lines = [GUIDES[d["literal"]].rstrip(),"","Questions"]
    for k,item in d["questions"].items():
        lines.append(k+" | "+item["objective"])
        if item.get("note"):
            lines.append("Return note | "+item["note"])
    lines.extend(["","Shared investigations"])
    lines.extend(" ".join(ids)+" | "+title for title,ids in by_title.items())
    return "\n".join(lines)+"\n"


def terms(s):
    return set(re.findall(r"[^\W_]+",s.casefold()))


def search_index(d):
    post = collections.defaultdict(set)
    for k,v in d["records"].items():
        for word in terms(render("",v).replace("\nAssumptions ","\n")):
            post[word].add(k)
    return post


def select(d, cmd, postings):
    op,*args = cmd
    if len(cmd)>9 or any(len(x)>300 for x in cmd):
        return None
    if op=="open":
        return args if args and set(args)<=d["records"].keys() else None
    if op not in ("find","suggest") or not 1<=len(args)<=3:
        return None
    if any(not re.fullmatch("[0-9]{1,2}",n) for n in args[1:]):
        return None
    wanted = int(args[1]) if len(args)>1 else 2
    skip = int(args[2]) if len(args)>2 else 0
    if not 1<=wanted<=8:
        return None
    if op=="find":
        words = terms(args[0])
        if not d["literal"] or not words:
            return None
        hits = set.intersection(*(postings.get(w,set()) for w in words))
        ordered = [k for k in d["order"] if k in hits]
    else:
        ordered = d["suggestions"].get(args[0])
        if ordered is None:
            return None
    return ordered[skip:skip+wanted]


def response(d, cmd, event, left, index):
    if cmd==["start"]:
        return opening(d),[],0,"opening"
    if cmd==["calc"]:
        meta = event["python"]
        return f"Python exit {meta['status']}\n{meta['text']}\n",[],0,"calculation"
    if cmd==["finish"]:
        return "Submission received.\n",[],0,"finish"
    if cmd==["status"]:
        return "Session open.\n",[],0,"status"
    if cmd in (["refused","input"],["refused","finish"]):
        return "Invalid command. Supply at most 8192 UTF-8 bytes including arguments.\n",[],0,"bad_command"
    possible = select(d,cmd,index)
    if possible is None:
        return "Unknown command or argument. See your opening brief.\n",[],0,"bad_command"
    refs,price = [],0
    for k in possible:
        amt = d["costs"][k][0]
        if amt+price>left:
            break
        refs.append(k)
        price += amt
    if not refs:
        return ("No deliverable records for this request and remaining allowance.\n",[],0,
                "no_budget" if possible else "no_hits")
    text = "".join(render(k,d["records"][k]) for k in refs)
    return text,refs,price,"cut_short" if len(refs)<len(possible) else "evidence"


def parse_answer(text,d):
    ans = decode(text)
    check(type(ans) is dict and ans.keys()==d["questions"].keys(),"question set")
    for v in ans.values():
        if v is None:
            continue
        check(type(v) is list and 2<=len(v)<=4 and all(type(k) is str for k in v), "entry")
        n,*refs = v
        check(re.fullmatch(r"-?[0-9]{1,120}(/[1-9][0-9]{0,119})?",n) and str(F(n))==n, "number")
        check(len(refs)==len(set(refs)) and set(refs)<=d["records"].keys(),"sources")
    return ans


def replay(i,d,r,index):
    """Validate the archived wire measurements. Never execute a calculator payload."""
    state = r["terminal"]
    events = r.get("events",[])
    counts, replies, byte_counts, by_op = Counter(),Counter(),Counter(),Counter()
    spent, cpu, last_time, repeated = 0,0,0,0
    delivered, offers, prices, ans = [],[],Counter(),None
    if i==17:
        check(state=="unopened" and set(r)=={"slot","terminal"},"unopened record")
    else:
        check(events and r["allowance_ns"]==WALL, "window")
        check(all(type(r[k]) is int and r[k]>0 for k in ("start","clock")),"clock")
        check(r["input"]==h(canonical(d)), "input mismatch")
        if i==16:
            check(state=="interrupted" and len(events)==1 and set(r)==
                  {"allowance_ns","start","clock","slot","input","events","terminal"}, "interruption")
        else:
            check(state in ("received","expired","unconfirmed","cpu"), "terminal status")
            check(r["client"]==DIGESTS["ask.py"] and r["observer"]==DIGESTS["observe.py"],"instruments")
            check(all(type(r[k]) is int and r[k]>=0 for k in ("elapsed","observer_cpu","setup_ns")),
                  "negative duration")
    previous_ok = False
    for j,e in enumerate(events):
        last = j+1==len(events)
        req = e["request"]
        check(type(req) is list and len(req)==2 and e["request_sha256"]==h(canonical(req)), "request hash")
        cmd,payload = req
        check(type(cmd) is list and cmd and all(type(v) is str for v in cmd)
              and type(payload) is str and (not payload or cmd in (["calc"],["finish"]))
              and sum(len(k.encode())+1 for k in cmd)+len(payload.encode())<=8192, "request syntax")
        check((j==0)==(cmd==["start"]) and (j or not payload), "opening sequence")
        check(type(e["at"]) is int and last_time<=e["at"]<=r.get("elapsed",WALL), "request timing")
        terminal = cmd in (["finish"],["refused","finish"])
        check(not terminal or last,"multiple finals")
        op = cmd[0]
        counts[op]+=1
        if "python" in e:
            p = e["python"]
            check(cmd==["calc"] and set(p)=={"status","cpu","text"} and type(p["text"]) is str
                  and (type(p["status"]) is int or p["status"]=="timeout") and
                  type(p["cpu"]) in (int,float) and math.isfinite(p["cpu"]) and p["cpu"]>=0,
                  "child measurement")
            cpu += round(p["cpu"]*1_000_000)
        if "sent" not in e:
            check(last and state in ("expired","cpu") and set(e)<={"at","request","request_sha256","python"},
                  "missing receipt")
            replies["unsent"]+=1
            break
        check(cmd!=["calc"] or ("python" in e and e["python"]["status"]!="timeout"),"calculation")
        check(all(type(e[k]) is int for k in ("stamp","offered","sent","bytes","charge")) and
              e["at"]<=e["stamp"]<=e["offered"]<=e["sent"]<=r.get("elapsed",WALL) and
              e["stamp"]<WALL and (e["sent"]<WALL or (last and state=="expired")) and cpu<=CPU,
              "delivery timing")
        body,refs,charge,kind=response(d,cmd,e,BUDGET-spent,index)
        check(e["sources"]==refs and e["charge"]==charge,"reference or charge mismatch")
        spent+=charge
        check(spent<=BUDGET,"overspend")
        by_op[op]+=charge
        for k in refs:
            price=d["costs"][k][0]
            repeated+=price if k in offers else 0
            prices[k]+=price
            offers.append(k)
        remaining = 360 - e["stamp"]/1_000_000_000
        prefix = (f"[remaining {remaining:.2f}s | {BUDGET-spent} evidence tokens | "
                  f"{30-cpu/1_000_000:.3f} child CPU s]\n")
        wire=(prefix+body).encode()
        check(e["bytes"]==len(wire) and e["sha256"]==h(wire), "reply hash or bytes")
        check(e["ack"] in (None,"ok "+h(wire),"no "+h(wire)), "ack hash")
        previous_ok = e["ack"]=="ok "+h(wire) and e["sent"]<WALL
        if previous_ok:
            delivered.extend(refs)
        else:
            replies["unconfirmed_or_late"]+=1
            check((j and not terminal) or (last and state in ("expired","unconfirmed")), "unconfirmed boundary")
        byte_counts["meter"]+=len(prefix.encode())
        byte_counts["evidence" if refs else kind]+=len(body.encode())
        replies[kind]+=1
        last_time=e["sent"]
    if state=="received":
        check(previous_ok and terminal and "sent" in events[-1], "absent answer")
        try:
            ans=parse_answer(payload,d)
        except (ValueError,TypeError,RecursionError):
            state="invalid"
    elif state=="expired":
        check(r["elapsed"]>=WALL or events[-1].get("python",{}).get("status")=="timeout", "early expiry")
        check(not (terminal and previous_ok and "sent" in events[-1]), "ignored final")
    elif state=="cpu":
        check(cpu>CPU,"spurious cpu")
    elif state=="unconfirmed":
        check(not previous_ok and (terminal or len(events)==1),"spurious confirmation failure")
    elapsed=r.get("elapsed",last_time)
    costs=dict(tokens=spent, elapsed_ns=elapsed, cpu_us=cpu)
    conservative=costs.copy() if ans is not None else dict(tokens=BUDGET,elapsed_ns=WALL,cpu_us=CPU)
    return dict(i=i,state=state,answer=ans,delivered=delivered,offered=offers,prices=prices,
                repeat_tokens=repeated,observed=costs,conservative=conservative,counts=counts,
                charged_by_tool=by_op,replies=replies,bytes=byte_counts,clock=r.get("clock"),
                setup_ns=r.get("setup_ns"),observer_cpu_ns=r.get("observer_cpu"))


def score(key, answer, delivered):
    expected,needed = key
    required = set(needed)
    attempted = answer is not None and answer is not False
    value = answer[0] if attempted else None
    refs = set(answer[1:]) if attempted else set()
    valid = answer is not False  # False means no valid final, None means explicit null
    number = valid and expected==value
    sources = valid and refs==required
    grounded = refs<=delivered
    supported = expected is not None
    correct = number and sources and grounded
    available = supported and required<=delivered
    return dict(n=1,valid=valid,supported=supported,number=number,sources=sources,full=correct,
                supported_number=number and supported,supported_sources=sources and supported,
                supported_full=supported and correct,null_full=not supported and correct,
                available_supported=available,available_with_valid=available and valid,
                failed_with_evidence=available and not valid,miss_after_delivery=available and valid and not correct,
                missing_evidence=supported and not available,attempted=attempted,unseen=not grounded,
                claims_on_null=attempted and not supported,incorrect_claims=attempted and not correct,
                false_abstentions=valid and not attempted and supported,
                all_null_if_valid=valid and not supported,all_null_if_always_on_time=not supported,
                ungrounded_would_pass=number and sources and not grounded)


def summarize(events):
    flat = []
    for t in events:
        for item in t["items"]:
            flat.append(item["score"])
    return {k:sum(x[k] for x in flat) for k in flat[0]} if flat else {}


def trials(rows, schedule, bank, maps, key, replayed):
    _,_,field,qid,_,_ = bank
    collection=[]
    for (_,r),plan,data in zip(rows,schedule,replayed):
        b = plan["block"]
        trans=maps[b]
        answered=data["answer"]
        delivered={trans[k] for k in data["delivered"]}
        items=[]
        for j,original in enumerate(plan["questions"],1):
            q=qid[original]
            submitted=answered[f"Q{j}"] if answered is not None else False
            if submitted:
                submitted=[submitted[0]]+[trans[k] for k in submitted[1:]]
            items.append(dict(q=q,field=field[original],score=score(key[q],submitted,delivered)))
        collection.append(dict(data,items=items,method=plan["method"],block=b,group=plan["session"]))
    return collection


def load():
    freeze,closed=as_json("freeze"),as_json("closed")
    for name in ("ask.py","desk.py","observe.py","score.py","supply.py","view.py","protocol.md",
                 "guide.txt","only.txt","launch.txt"):
        check(h(raw(name))==freeze["instrument"][name],"instrument "+name)
    for literal,name in ((True,"guide.txt"),(False,"only.txt")):
        GUIDES[literal]=raw(name).decode()
    raw("interruption.md")
    source,predictions,schedule,stress=map(as_json,("catalogue","predictions","order","stress"))
    check(DIGESTS["order.json"]==ORDER_HASH, "order supplement")
    check(h(DIGESTS["predictions.json"]+"  review/predictions.json\n")==
          freeze["instrument"]["reader.sha256"], "reader commitment")
    lines=[gzip.decompress(raw(name+".jsonl.gz")).splitlines(keepends=True) for name in ("slots","runs")]
    rows=verify_lines(*lines,freeze,closed)
    bank=project(source)
    keys=as_key(source,predictions,bank[3],bank[4])
    reconstructed,missing=arithmetic()
    check(keys[0]==reconstructed,"public arithmetic discrepancy")
    check(set(stress)=={k for k,v in predictions.items() if v["ambiguity"]}, "stress set")
    maps,design=validate_design(rows,schedule,freeze,bank,keys)
    indexes=[search_index(rows[j][0]) for j in (0,48)]
    receipts=[replay(i,d,r,indexes[t["block"]]) for i,((d,r),t) in enumerate(zip(rows,schedule),1)]
    samples=[trials(rows,schedule,bank,maps,key,receipts) for key in keys]
    report=dict(input_sha256=dict(sorted(DIGESTS.items())),initial_review_pin=PIN,order_supplement=ORDER_HASH,
                canonical_slots=len(rows),verified_closing_lines=len(receipts),projection=bank[-1],
                design=design,key_differences=[k for k in keys[0] if keys[0][k]!=keys[1][k]],
                arithmetic_matches_author=True,absence_reasons=missing)
    return report,samples,keys,stress,(lines,freeze,closed,rows,schedule,bank,maps,indexes,receipts)


def select_arm(tr, name):
    return [t for t in tr if t["method"]==name]


def total_dict(rows, field):
    out = Counter()
    for row in rows:
        out.update(row[field])
    return dict(out)


def ratio(n,d):
    return round(n/d,6) if d else None


def costs(tr, field, success):
    total = total_dict(tr,field)
    return dict(total=total, tokens_per_full=ratio(total.get("tokens",0),success),
                seconds_per_full=ratio(total.get("elapsed_ns",0),success*10**9),
                child_cpu_seconds_per_full=ratio(total.get("cpu_us",0),success*10**6))


def arm_breakdown(tr):
    stats = summarize(tr)
    per_window = [sum(x["score"]["full"] for x in t["items"]) for t in tr]
    counts = total_dict(tr,"counts")
    return dict(scores=stats,windows=len(tr),states=Counter(t["state"] for t in tr),
                perfect_windows=per_window.count(8),score_distribution=Counter(per_window),
                commands=counts,windows_using={k:sum(t["counts"][k]>0 for t in tr) for k in counts},
                windows_charged={k:sum(t["charged_by_tool"][k]>0 for t in tr)
                                 for k in ("open","suggest","find")},
                charged_by_tool=total_dict(tr,"charged_by_tool"),replies=total_dict(tr,"replies"),
                response_bytes=total_dict(tr,"bytes"),offered_records=sum(len(t["offered"]) for t in tr),
                confirmed_records=sum(len(t["delivered"]) for t in tr),
                distinct_within_window=sum(len(set(t["delivered"])) for t in tr),
                repeat_tokens=sum(t["repeat_tokens"] for t in tr),
                observed_lower_bound=costs(tr,"observed",stats["full"]),
                conservative=costs(tr,"conservative",stats["full"]),
                setup_ns=sum(t["setup_ns"] or 0 for t in tr),
                observer_cpu_ns=sum(t["observer_cpu_ns"] or 0 for t in tr))


def tally(pairs):
    ties=sum(a==b for a,b in pairs)
    return dict(wins=sum(a>b for a,b in pairs),ties=ties,losses=sum(a<b for a,b in pairs),
                both_full=sum(a and b for a,b in pairs),both_miss=sum(not a and not b for a,b in pairs))


def paired(left,right):
    a,b=({(t["block"],t["group"],x["q"]):x for t in subset for x in t["items"]}
         for subset in (left,right))
    check(a.keys()==b.keys(),"unpaired comparison")
    groups=collections.defaultdict(list)
    for k,v in a.items():
        point=(v["score"]["full"],b[k]["score"]["full"])
        for name in ("all",f"block_{k[0]}",v["field"],f"block_{k[0]} {v['field']}"):
            groups[name].append(point)
    return {name:tally(pairs) for name,pairs in groups.items()}


def compact_score(tr, pricing="conservative", drop_field=None, counterfactual=None, source_fields=None):
    scores=summarize(tr)
    token_sum=sum(t[pricing]["tokens"] for t in tr)
    if counterfactual=="no_repeats":
        token_sum-=sum(t["repeat_tokens"] for t in tr if t["answer"] is not None)
    if drop_field is not None:
        # This allocation is a sensitivity assumption, not a measured per-question cost.
        for t in tr:
            if t["answer"] is not None:
                token_sum-=sum(p for k,p in t["prices"].items() if source_fields[t["block"]][k]==drop_field)
            else:
                token_sum-=BUDGET//4
    full=scores.get("full",0)
    supported=scores.get("supported_full",0)
    correct_null=scores.get("null_full",0)
    if counterfactual in ("recover_all","recover_only","recover_interruptions"):
        for t in tr:
            if (t["answer"] is not None or
                (counterfactual=="recover_only" and t["method"]!="only") or
                (counterfactual=="recover_interruptions" and t["i"] not in (16,17))):
                continue
            for x in t["items"]:
                full+=1
                supported+=x["score"]["supported"]
                correct_null+=not x["score"]["supported"]
    if counterfactual=="silent_null":
        full=correct_null=scores.get("all_null_if_always_on_time",0)
        supported=token_sum=0
    if counterfactual=="no_null_credit":
        full=supported
    return dict(n=scores.get("n",0),full=full,supported=supported,null=correct_null,tokens=token_sum,
                per_full=ratio(token_sum,full))


def rule(a,b):
    conditions=dict(full=a["full"]>b["full"],supported=a["supported"]>=b["supported"],
                    null=a["null"]>=b["null"],
                    efficiency=bool(a["full"] and b["full"] and
                                    a["tokens"]*b["full"]<=b["tokens"]*a["full"]))
    return dict(left=a,right=b,pass_numeric=all(conditions.values()),
                failed=[k for k,v in conditions.items() if not v])


def contrast(tr,**kwargs):
    return rule(*(compact_score(select_arm(tr,m),**kwargs) for m in ARMS[:2]))


def filtered(tr,keep):
    return [dict(t,items=[x for x in t["items"] if keep(x)]) for t in tr]


def matched(tr,keep):
    armsets=[{(t["block"],t["group"]) for t in select_arm(tr,m) if keep(t)} for m in ARMS[:2]]
    return [t for t in tr if t["method"] in ARMS[:2] and (t["block"],t["group"]) in set.intersection(*armsets)]


def sensitivity(tr,source_fields):
    result = {"all":contrast(tr)}
    for b in (0,1):
        result[f"block_{b}"]=contrast([t for t in tr if t["block"]==b])
    for name,keep in (("both_valid",lambda t:t["answer"] is not None),
                      ("both_after_restart",lambda t:t["i"]>=18),
                      ("both_before_restart",lambda t:t["i"]<=15)):
        sample=matched(tr,keep)
        if sample:
            result[name]=contrast(sample)
    result["observed_lower_bound"]=contrast(tr,pricing="observed")
    for treatment in ("no_repeats","recover_all","recover_only","silent_null","no_null_credit"):
        result[treatment]=contrast(tr,counterfactual=treatment)
    result["omit_ambiguous"]=contrast(filtered(tr,lambda x:x["q"] not in ("Q35","Q47","Q62")))
    result["omit_single_window_unmatched"]={t["i"]:contrast([x for x in tr if x["i"]!=t["i"]])
                                              for t in tr if t["method"] in ARMS[:2]}
    result["omit_session_both_orders"]={g:contrast([t for t in tr if t["group"]!=g]) for g in range(8)}
    result["omit_pair_one_order"]={f"{b}/{g}":contrast(
        [t for t in tr if (t["block"],t["group"])!=(b,g)]) for b,g in itertools.product(range(2),range(8))}
    fields=sorted({x["field"] for t in tr for x in t["items"]})
    result["omit_field_retain_costs"]={}
    result["omit_field_allocate_costs"]={}
    for field in fields:
        rest=filtered(tr,lambda x:x["field"]!=field)
        result["omit_field_retain_costs"][field]=contrast(rest)
        result["omit_field_allocate_costs"][field]=contrast(rest,drop_field=field,source_fields=source_fields)
    a,b=result["all"]["left"],result["all"]["right"]
    result["extra_ranked_tokens_to_first_efficiency_failure"]=(b["tokens"]*a["full"])//b["full"]+1-a["tokens"]
    return result


def dependence(tr):
    def diff(sub):
        a,b=[summarize(select_arm(sub,m))["full"] for m in ARMS[:2]]
        return a-b
    cells=[[diff([t for t in tr if (t["group"],t["block"])==(g,b)]) for b in (0,1)] for g in range(8)]
    deltas=[sum(d) for d in cells]
    flips=[sum(sign*v for sign,v in zip(s,deltas)) for s in itertools.product((-1,1), repeat=8)]
    observed=sum(deltas)
    return dict(paired_full_deltas_by_group_and_block=cells,group_deltas=deltas,
                groups_wtl=[sum(x>0 for x in deltas),deltas.count(0),sum(x<0 for x in deltas)],
                sign_flips=len(flips),at_least_observed=sum(v>=observed for v in flips),
                at_least_as_extreme=sum(abs(v)>=abs(observed) for v in flips))


def chrono(tr):
    starts = [t for t in tr if t["clock"] is not None]
    actual = sorted(starts,key=lambda t:t["clock"])
    check([t["i"] for t in actual] == [i for i in range(1,97) if i!=17],"launch inversion")
    def utc(ns):
        if ns is None:
            return None
        return datetime.datetime.fromtimestamp(ns//1_000_000_000,datetime.timezone.utc).isoformat()
    result = dict(first_start_utc=utc(actual[0]["clock"]),last_start_utc=utc(actual[-1]["clock"]),
                  observed_order=[t["i"] for t in actual],no_start=[17])
    for name,condition in (("before",lambda i:i<16),("interrupted",lambda i:i in (16,17)),
                           ("after",lambda i:i>=18)):
        subset=[t for t in tr if condition(t["i"])]
        result[name]=dict(states=Counter(t["state"] for t in subset),commands=total_dict(subset,"counts"),
                          first_start_utc=utc(subset[0]["clock"]),last_start_utc=utc(subset[-1]["clock"]),
                          by_arm={m:compact_score(select_arm(subset,m)) for m in ARMS})
    return result


def analyze(tr,source_fields):
    arms={m:arm_breakdown(select_arm(tr,m)) for m in ARMS}
    checks={f"{l} vs {r}":paired(select_arm(tr,l),select_arm(tr,r)) for l,r in itertools.combinations(ARMS,2)}
    return dict(methods=arms,paired=checks,dependence=dependence(tr),sensitivity=sensitivity(tr,source_fields),
                phases=chrono(tr),recover_interrupted_perfect={m:compact_score(select_arm(tr,m),
                counterfactual="recover_interruptions") for m in ARMS})


def domains(maps):
    source=as_json("catalogue")
    original={x["id"]:study["domain"] for study in source["runs"] if study["share"] for x in study["attempts"]}
    blinded={v:original[k] for k,v in labels(original,"R").items()}
    return [{k:blinded[v] for k,v in trans.items()} for trans in maps]


def alternate_results(keys,stress,rows,schedule,bank,maps,receipts):
    variants={}
    for count in range(1,4):
        for combo in itertools.combinations(sorted(stress),count):
            changes={k:(stress[k]["answer"],tuple(sorted(stress[k]["targets"]))) for k in combo}
            tr=trials(rows,schedule,bank,maps,keys[0]|changes,receipts)
            variants["+".join(combo)]=dict(comparison=contrast(tr),
                methods={m:compact_score(select_arm(tr,m)) for m in ARMS})
    return variants


def altered(part):
    lines,freeze,closed,rows,schedule,bank,maps,indexes,receipts=part
    passed=[]
    def reject(name,reason,fn,*args):
        try:
            fn(*args)
        except ValueError as exc:
            check(str(exc)==reason,"unexpected rejection in "+name+" "+str(exc))
            passed.append(name)
        else:
            raise ValueError("accepted tamper in "+name)
    def test(name,ok):
        check(ok,name)
        passed.append(name)

    changed=copy.deepcopy(rows[0][0])
    changed["literal"]=False
    reject("slot line changed","slot digest",verify_lines,
           [(canonical(changed)+"\n").encode(),*lines[0][1:]],lines[1],freeze,closed)
    changed=dict(rows[0][1],elapsed=1)
    reject("closing line changed","closing digest",verify_lines,lines[0],
           [(canonical(changed)+"\n").encode(),*lines[1][1:]],freeze,closed)
    reject("missing run line","count",verify_lines,lines[0],lines[1][1:],freeze,closed)
    reject("duplicate run","slot pairing",verify_lines,lines[0],[lines[1][0],*lines[1][:-1]],freeze,closed)
    rejected_plan=copy.deepcopy(schedule)
    rejected_plan[0]["method"]="only"
    reject("arm relabeled","schedule",validate_design,rows,rejected_plan,freeze,bank,())
    original=rows[0][0]
    record=next(iter(original["records"]))
    stale=copy.deepcopy(original)
    stale["records"][record]["title"]="withheld"
    reject("stale content against current projection","desk evidence",validate_design,
           [(stale,rows[0][1]),*rows[1:]],schedule,freeze,bank,())
    failed=rows[15]
    reject("partial case promoted","interruption",replay,16,failed[0],dict(failed[1],terminal="received"),indexes[0])
    reject("unopened case carries a result","unopened record",replay,17,rows[16][0],
           dict(rows[16][1],answer={}),indexes[0])
    j=next(i for i,t in enumerate(receipts) if t["state"]=="received" and t["offered"])
    desk,run=rows[j]
    index=indexes[schedule[j]["block"]]
    idx=next(i for i,e in enumerate(run["events"]) if e.get("sources"))
    def mutation(name,error,n,**values):
        fake=copy.deepcopy(run)
        fake["events"][n].update(values)
        reject(name,error,replay,j+1,desk,fake,index)
    mutation("replaced request","request hash",idx,request=[["status"],""])
    mutation("zero evidence charge","reference or charge mismatch",idx,charge=0)
    mutation("missing delivered reference","reference or charge mismatch",idx,sources=[])
    mutation("false delivery length","reply hash or bytes",idx,bytes=0)
    mutation("substituted reply hash","reply hash or bytes",idx,sha256="f"*64)
    mutation("backwards clock","request timing",idx,at=0)
    late=copy.deepcopy(run)
    late["elapsed"]=WALL+1
    late["events"][-1]["sent"]=WALL
    reject("deadline equality","delivery timing",replay,j+1,desk,late,index)
    mutation("missing finish acknowledgment","unconfirmed boundary",-1,ack=None)
    mutation("wrong acknowledgment","ack hash",idx,ack="ok "+"f"*64)
    changed=copy.deepcopy(run)
    changed["events"][idx]["ack"]=None
    no_ack=replay(j+1,desk,changed,index)
    test("unconfirmed evidence charged and withheld",
         no_ack["observed"]==receipts[j]["observed"] and
         len(no_ack["delivered"])+len(run["events"][idx]["sources"])==len(receipts[j]["delivered"]))
    changed=copy.deepcopy(run)
    final=changed["events"][-1]
    final.update(request=[["finish"],'{"Q1":null,"Q1":null}'])
    final["request_sha256"]=h(canonical(final["request"]))
    invalid=replay(j+1,desk,changed,index)
    test("bad final fails whole desk at full cost",invalid["state"]=="invalid" and invalid["answer"] is None
         and invalid["conservative"]==dict(tokens=BUDGET,cpu_us=CPU,elapsed_ns=WALL))
    empty=dict.fromkeys(desk["questions"])
    for number in ("0/2","1/1","01","-0","2/4","1.0"):
        reject("noncanonical "+number,"number",parse_answer,canonical(dict(empty,Q1=[number,record])),desk)
    reject("duplicate citation","sources",parse_answer,canonical(dict(empty,Q1=["1",record,record])),desk)
    reject("unlisted citation","sources",parse_answer,canonical(dict(empty,Q1=["1","R00"])),desk)
    reject("duplicate field","duplicate key",parse_answer,'{"Q1":null,"Q1":null}',desk)
    test("all-null final is permitted",parse_answer(canonical(empty),desk)==empty)
    test("failed trial cannot earn null",not score((None,()),False,set())["full"])
    test("undelivered exact answer fails",not score(("3",("R01",)),["3","R01"],set())["full"])
    test("wrong value fails",not score(("3",("R01",)),["4","R01"],{"R01"})["full"])
    test("surplus source fails",not score(("3",("R01",)),["3","R01","R02"],{"R01","R02"})["full"])
    test("order irrelevant",score(("3",("R01","R02")),["3","R02","R01"],{"R01","R02"})["full"])
    onlydesk=next(d for d,_ in rows if not d["literal"])
    test("find disabled on ranking-only desk",select(onlydesk,["find","cyan"],index) is None)
    price=desk["costs"][record][0]
    repeated=["open",record,record]
    test("repeat cost and first over-budget stop",
         response(desk,repeated,{},2*price,index)[2]==2*price and
         response(desk,repeated,{},2*price-1,index)[1]==[record])
    test("no disclosure via empty-result wording",
         response(desk,repeated,{},price-1,index)[0]==response(desk,["find","nonexistent"],{},BUDGET,index)[0])
    # Retain official rule boundary inequalities with integer cross-products.
    a=dict(full=2,supported=1,null=1,tokens=8)
    b=dict(full=1,supported=1,null=0,tokens=4)
    test("efficiency equality allowed",rule(a,b)["pass_numeric"])
    test("one more charged token can fail efficiency",rule(dict(a,tokens=9),b)["failed"]==["efficiency"])
    test("full must improve strictly","full" in rule(a,a)["failed"])
    return passed


def audit_tools(rows,tr,key,maps):
    by_method={}
    for m in ARMS:
        totals=Counter()
        for t in select_arm(tr,m):
            d,r=rows[t["i"]-1]
            trans=maps[t["block"]]
            active=collections.defaultdict(set)
            for e in r.get("events",[]):
                if "sent" in e and e["sent"]<WALL and e["ack"]=="ok "+e["sha256"]:
                    for k in e["sources"]:
                        active[trans[k]].add(e["request"][0][0])
            for j,x in enumerate(t["items"],1):
                targets=set(key[x["q"]][1])
                if not targets:
                    continue
                hints=d["suggestions"][f"Q{j}"]
                totals["positive_requests"]+=1
                for cutoff in (2,8,24):
                    if targets<={trans[k] for k in hints[:cutoff]}:
                        totals[f"covered_by_first_{cutoff}_for_that_question"]+=1
                if x["score"]["full"]:
                    for op in ("find","open","suggest"):
                        if any(active[k]=={op} for k in targets):
                            totals[f"needed_one_exclusive_{op}_in_recorded_trace"]+=1
                        if all(op in active[k] for k in targets):
                            totals[f"all_obtained_through_{op}"]+=1
        by_method[m]=totals
    return by_method


def event_report(tr,parts):
    _,_,_,rows,schedule,bank,maps,indexes,receipts=parts
    without_receipt=[]
    for t in tr:
        if not t["replies"]["unsent"]:
            continue
        d,r=rows[t["i"]-1]
        e=r["events"][-1]
        _,refs,price,_=response(d,e["request"][0],e,BUDGET-t["observed"]["tokens"],indexes[t["block"]])
        without_receipt.append(dict(trial=t["i"],remaining_ns_at_request=WALL-e["at"],
                                    potential_records=len(refs),potential_charge=price))
    prior=as_json("catalogue")
    opaque=[q["id"] for q in prior["questions"]]
    for study in prior["runs"]:
        opaque.append(study["id"])
        opaque.extend(x["id"] for x in study["attempts"])
    revealed=[]
    for t,(d,r) in zip(tr,rows):
        text=canonical(r.get("events",[]))+" "+opening(d)
        if any(k in text for k in opaque):
            revealed.append(t["i"])
    windows=[]
    for t in tr:
        stats=summarize([t])
        windows.append(dict(trial=t["i"],method=t["method"],block=t["block"],session=t["group"],
                            status=t["state"],observed=t["observed"],available_supported=stats["available_supported"],
                            supported=stats["supported_full"],null=stats["null_full"],full=stats["full"],
                            missed=[x["q"] for x in t["items"] if not x["score"]["full"]]))
    return dict(windows=windows,opaque_id_hits=revealed,unreceipted_commands=without_receipt,
                known_closed_elapsed_ns=sum(t["observed"]["elapsed_ns"] for t in tr if t["i"] not in (16,17)),
                totals=arm_breakdown(tr))


def main():
    tic,cpu0=time.perf_counter(),time.process_time()
    output,both,keys,stress,parts=load()
    lines,freeze,closed,rows,schedule,bank,maps,indexes,receipts=parts
    fields=domains(maps)
    output["arm_names"]=NAMES
    output["common"] = event_report(both[0],parts)
    output["tools"] = audit_tools(rows,both[0],keys[0],maps)
    output["alteration_tests_passed"]=altered(parts)
    complete=[analyze(tr,fields) for tr in both]
    output["official"]={}
    for name,key,detail in zip(("author","reader"),keys,complete):
        output["official"][name]=dict(
            normalized_key_sha256=h(canonical(key)),analysis_sha256=h(canonical(detail)),
            numerical_rule=detail["sensitivity"]["all"],
            scores={m:detail["methods"][m]["scores"] for m in ARMS})
    output["author_analysis"]=complete[0]
    if complete[0]!=complete[1]:
        output["reader_analysis"]=complete[1]
    output["analyses_identical"]=complete[0]==complete[1]
    output["variants"]=alternate_results(keys,stress,rows,schedule,bank,maps,receipts)
    output["numeric_gate_both"]=all(x["sensitivity"]["all"]["pass_numeric"] for x in complete)
    output["disclosure_scope"]="No private fields found in verified replies. Host compliance cannot be certified."
    output["request_sha256"]=h((OUTPUT.parent/"request.md").read_bytes())
    data=(json.dumps(output,indent=2,ensure_ascii=False,allow_nan=False,sort_keys=True)+"\n").encode()
    (OUTPUT/"result.json").write_bytes(data)
    print("result.json",h(data))
    print(f"CPU {time.process_time()-cpu0:.6f} seconds. Elapsed {time.perf_counter()-tic:.6f} seconds.")


if __name__=="__main__":
    main()
