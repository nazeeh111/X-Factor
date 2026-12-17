"""Independent public projection, exact calculations, two-key and clue tests.

Inputs are pinned in replay.py. The alias table and equations below come from
reading the supplied packet. Neither frozen answer key supplies an operand.
"""
import hashlib
import json
import re
import resource
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import comb, prod
from pathlib import Path

if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__):
    raise SystemExit("Use python3 -IBS")
cap = resource.getrlimit(resource.RLIMIT_CPU)[1]
resource.setrlimit(resource.RLIMIT_CPU, (30 if cap == resource.RLIM_INFINITY else min(30, cap), cap))

def strict_pairs(rows):
    unique = dict(rows)
    assert len(rows) == len(unique)
    return unique

def invalid(s):
    raise ValueError(s)

def read(path):
    text = Path(path).read_text(encoding="utf-8")
    return json.loads(text, object_pairs_hook=strict_pairs, parse_constant=invalid)

def save(path, data):
    Path(path).write_text(json.dumps(data,indent=2,sort_keys=True,ensure_ascii=False,
                                     allow_nan=False) + "\n",encoding="utf-8")

def rid(n):
    return f"R{n:02d}"

def qid(n):
    return f"Q{n:02d}"

def alias(names,prefix):
    def key(n):
        return hashlib.sha256(("x-factor/application/second-reader/1/"+prefix+"/"+n).encode()).digest()
    return {v:f"{prefix}{i:02d}" for i,v in enumerate(sorted(names,key=key),1)}

def flatten(catalogue):
    visible = {}
    for run in catalogue["runs"]:
        if run["share"] is False:
            continue
        assert run["share"] is True
        for a in run["attempts"]:
            post = "updated" in a
            report = a["updated"] if post else a["check"]
            tag = report["status"]
            record = {"reassessed":post,"status":tag,"title":run["objective"]}
            if tag == "unresolved":
                record["diagnostic"] = report["detail"]
            else:
                record["claim"] = report["verified_claim"]
                if tag == "conditional":
                    record["detail"] = report["detail"]
                    record["assumptions"] = report["assumptions"]
                else:
                    assert tag == "partial"
            assert a["id"] not in visible
            visible[a["id"]] = record
    rmap = alias(visible,"R")
    qmap = alias([q["id"] for q in catalogue["questions"]],"Q")
    records = {rmap[k]:v for k,v in visible.items()}
    questions = {qmap[q["id"]]:{k:q[k] for k in ["objective","note"] if k in q}
                 for q in catalogue["questions"]}
    return {"questions":questions,"records":records},rmap,qmap

# Each row names a setting then maps the visible measurement to its R label.
# For failed records the quantity in the slot is a (measured, forecast) pair.
slots = {
    "mw":{1:54,2:52,3:5,6:67,9:48}, "mf":{1:46,2:45,3:19,6:77,9:50},
    "mk":{2:49,4:15,8:57,12:78,16:64}, "mo":{4:34,5:71,6:2,8:33,10:28},
    "pa":{"Z":24,"M":35,"Q":8,"K":36,"E":62},
    "pc":{"Z":9,"M":70,"Q":23,"K":29,"E":43},
    "ph":{"Z":63,"M":44,"Q":80,"K":56,"E":39},
    "pg":{"Z":55,"M":61,"Q":7,"K":13,"E":27},
    "el":{"P":16,"W":37,"N":38,"T":58,"I":21},
    "er":{"P":79,"W":59,"N":47,"T":68,"I":41},
    "et":{"P":31,"W":10,"N":6,"T":69,"I":73},
    "ec":{"P":72,"W":53,"N":25,"T":30,"I":18},
    "vs":{6:65,7:66,8:1,9:20,10:14}, "vl":{6:51,7:75,8:12,9:4,10:17},
    "vb":{7:60,8:11,9:26,10:74,11:40}, "vd":{8:22,9:3,10:42,11:32,12:76}
}
conditional = {
    "mf":{"threading":"weft","side loops":"both retained"},
    "mo":{"heel":"folded inward"},
    "ph":{"activity":2,"surface":"intact glaze"},
    "pg":{"activity":2,"surface":"intact glaze"},
    "et":{"feed":"cut tickets","priority override":"off"},
    "ec":{"feeder":"latched"},
    "vl":{"red hooks":"sounded","pickup":"kept"},
    "vd":{"marginal ties":"retained"}
}
failed = {21,29,39,40,42,48,53,78}
changed = {24,26,28,37,39,42,53,78}

def parse(recordbook):
    assert set(recordbook) == {rid(i) for i in range(1,81)}
    facts = {}
    titles = set()
    for k, row in slots.items():
        family = {recordbook[rid(i)]["title"] for i in row.values()}
        assert len(family) == 1 and not titles.intersection(family)
        titles.update(family)
        for metric,i in row.items():
            r = recordbook[rid(i)]
            assert i not in facts and r["reassessed"] is (i in changed)
            assert r["status"] == ("unresolved" if i in failed else
                                    "conditional" if k in conditional else "partial")
            assert r.get("assumptions") == (None if i in failed else conditional.get(k))
            if i in failed:
                ns = [int(x) for x in re.findall(r"[0-9]+",r["diagnostic"])]
                facts[i] = tuple(ns[2:4] if k.startswith("m") else ns[-2:])
                assert facts[i][0] != facts[i][1]
                continue
            ns = [int(x) for x in re.findall(r"[0-9]+",r["claim"])]
            if len(ns) == 2:
                assert k[0] in "mv" and metric in ns
                ns.remove(metric)
            assert len(ns) == 1
            facts[i] = ns[0]
    assert set(facts) == set(range(1,81))
    return facts

# Equations transcribed in packet order. Argument labels are R numbers.
# Sums over 6..7 or 7..9 presume integer pulse counts.
def solve(values):
    results = {}
    def calc(q,refs,fn):
        assert q not in results
        result = fn(*(values[r] for r in refs))
        assert type(result) in (F,int)
        results[q] = {"answer":str(result),"targets":sorted(map(rid,refs))}
    calc(2,[68],lambda t:t*F(5,8))
    calc(3,[22],lambda n:n*8)
    calc(4,[77,50,19],lambda a,b,c:a*b-c)
    calc(6,[37],lambda w:3*w)
    calc(7,[51,75],lambda a,b:2*a*b)
    calc(8,[47,59,79],lambda n,w,p:F(w,n)+F(p,n))
    calc(9,[45,71],lambda a,b:a*b)
    calc(11,[66,1,20],lambda a,b,c:a*c+b*b+c*a)
    calc(13,[44],lambda m:m)
    calc(15,[48],lambda obs:abs(obs[0]-obs[1]))
    calc(17,[21],lambda obs:F(obs[0],obs[1]))
    calc(18,[45,19,46],lambda a,b,c:a+b-c)
    calc(19,[26],lambda n:n)
    calc(20,[9,23,70],lambda z,q,m:F(q*z-m*m,z*z))
    calc(21,[75,12,4],lambda a,b,c:a*c+b*b+c*a)
    calc(22,[37,38],lambda w,n:F(w,n))
    calc(23,[35,36,24],lambda m,k,z:F(m-k,z))
    calc(25,[66],lambda n:comb(n,2))
    calc(26,[57,15,64],lambda a,b,c:F(a-b,c))
    calc(27,[72,25],lambda p,n:F(p,n))
    calc(28,[52,5,54],lambda a,b,c:a+b-c)
    calc(29,[63,44,80],lambda z,m,q:2*z+4*m+2*q)
    calc(30,[69,31],lambda t,p:F(t-p,t))
    calc(31,[60,32],lambda a,b:a*b)
    calc(32,[36,62],lambda k,e:F(k,e))
    calc(33,[26,11],lambda a,b:F(a,a+b))
    calc(34,[55,7,61],lambda z,q,m:F(q*z-m*m,z*z))
    calc(35,[18],lambda i:i)
    calc(36,[67],lambda n:n)
    calc(39,[6,10,31],lambda n,w,p:F(w,n)+F(p,n))
    calc(40,[12],lambda n:n)
    calc(42,[61,55],lambda m,z:F(m,z))
    calc(43,[15,49],lambda a,b:F(a-b,4))
    calc(44,[77],lambda n:n)
    calc(45,[70,9],lambda m,z:F(m,z))
    calc(46,[65,66],lambda a,b:2*a*b)
    calc(47,[22,3,32],lambda a,b,c:F(8*a+9*b+11*c,a+b+c))
    calc(48,[24],lambda z:z*(z-1))
    calc(51,[5,67],lambda a,b:F(a,b))
    calc(52,[50,19],lambda a,b:F(a-b,9))
    calc(54,[55],lambda z:2*z)
    calc(55,[26,14,76],lambda a,b,c:a*b+a*c)
    calc(56,[10,6,73],lambda w,n,i:F(w,n-i))
    calc(57,[28],lambda n:comb(n,2))
    calc(59,[37,16,58],lambda w,p,t:F(w,t)+F(p,t))
    calc(60,[68,79],lambda t,p:F(t-p,t))
    calc(61,[80,44],lambda q,m:F(q-m,2))
    calc(62,[43],lambda e:e)
    for q in [1,5,10,12,14,16,24,37,38,41,49,50,53,58,63,64]:
        assert q not in results
        results[q] = {"answer":None,"targets":[]}
    assert set(results) == set(range(1,65))
    return {qid(i):p for i,p in results.items()}

def project(key):
    result = {}
    for label, pair in key.items():
        assert type(pair["targets"]) is list
        refs = sorted(pair["targets"])
        value = pair["answer"]
        assert len(refs) <= 3 and len(set(refs)) == len(refs)
        assert (value is None) == (len(refs) == 0)
        if refs:
            assert type(value) is str and str(F(value)) == value
        result[label] = {"answer":value,"targets":refs}
    return result

def flag_clues(public,correct):
    records = public["records"]
    questions = public["questions"]
    groups = Counter(x["title"] for x in records.values())
    assert set(groups.values()) == {5}
    assert all(not re.search("[0-9]",x) for x in groups)
    def row_test(condition):
        pool = [k for k,q in questions.items() if condition(q)]
        histogram = Counter(len(correct[k]["targets"]) for k in pool)
        return [histogram[i] for i in range(4)]
    starts = [("notes",lambda q:"note" in q),
              ("no note",lambda q:"note" not in q),
              ("probability",lambda q:"probability" in q["objective"].lower()),
              ("choose or pick",lambda q:q["objective"].lower().startswith(("choose","pick"))),
              ("how many",lambda q:q["objective"].lower().startswith("how many")),
              ("count",lambda q:q["objective"].lower().startswith("count")),
              ("ordered",lambda q:"ordered" in q["objective"].lower().split()),
              ("what",lambda q:q["objective"].lower().startswith("what")),
              ("six-click",lambda q:"six-click" in q["objective"].lower())]
    clue_table = {label:row_test(fn) for label,fn in starts}
    print("Question-form diagnostics (zero to three needed)",clue_table)
    print("All-null no-delivery full credit",sum(not v["targets"] for v in correct.values()))
    # Give an imaginary title-only oracle the right titles, number per title and
    # support decision. Resolve ties uniformly within a title. This is explicitly
    # privileged and does not give a participant the answers or delivery rights.
    hit = F(0)
    arrangements = Counter()
    for k,v in correct.items():
        if not v["targets"]:
            continue
        multiplicity = Counter(records[r]["title"] for r in v["targets"])
        denom = prod(comb(groups[t],m) for t,m in multiplicity.items())
        arrangements[str(tuple(sorted(multiplicity.values())))] += 1
        hit += F(1,denom)
    print("Title multiplicities and expected supported exact-reference sets",dict(arrangements),str(hit))
    # Deliberately retrospective lucky-number probe. Closed to body text. Choose
    # the most lexically similar title and the first of its tied references when
    # a question asks 'how many jobs'. Guess its title multiplicity as a number.
    # Credits require that a real meter deliver that reference in the session.
    def terms(s):
        return {x for x in re.findall("[a-z]+",s.lower()) if len(x)>=4}
    df = Counter(term for title in groups for term in terms(title))
    probe = {}
    for weighting in ("plain","inverse"):
        guesses = {}
        for k,q in questions.items():
            wordset = terms(q["objective"]+" "+q.get("note",""))
            if "how many jobs" in q["objective"].lower():
                def score(r):
                    common = wordset & terms(records[r]["title"])
                    return sum(F(1,df[t]) for t in common) if weighting=="inverse" else len(common)
                top = max(sorted(records),key=score)
                guesses[k] = {"answer":str(groups[records[top]["title"]]),"targets":[top]}
            else:
                guesses[k] = {"answer":None,"targets":[]}
        probe[weighting] = {"nonempty":{k:v for k,v in guesses.items() if v["targets"]},
                            "if_delivered":sum(guesses[k]==v for k,v in correct.items())}
    print("Retrospective title-only exceptions",probe)
    return {"form_histogram":clue_table,"support_design":dict(arrangements),
            "privileged_expected_exact_reference_sets":str(hit),"retrospective":probe}

def main():
    public = read("evidence.json")
    facts = parse(public["records"])
    derived = solve(facts)
    author = read("cases/catalogue.json")
    reader = read("predictions.json")
    check,rmap,qmap = flatten(author)
    encoded = json.dumps(check,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+"\n"
    assert encoded.encode() == Path("evidence.json").read_bytes()
    # Physically remove all nonreleased fields before rebuilding.
    trimmed = {"runs":[],"questions":[]}
    for r in reversed(author["runs"]):
        if not r["share"]:
            continue
        rows = []
        for a in reversed(r["attempts"]):
            tag = "updated" if "updated" in a else "check"
            current = a[tag].copy()
            if current["status"] == "partial":
                del current["detail"]
            rows.append({"id":a["id"],tag:current})
        trimmed["runs"].append({"share":True,"attempts":rows,"objective":r["objective"]})
    trimmed["questions"] = [{k:q[k] for k in ("id","objective","note") if k in q}
                            for q in reversed(author["questions"])]
    assert flatten(trimmed) == (check,rmap,qmap)
    ids = [r["id"] for r in author["runs"]] + [q["id"] for q in author["questions"]]
    ids += [a["id"] for r in author["runs"] for a in r["attempts"]]
    assert len(ids) == len(set(ids)) == 184 and all(re.fullmatch("[a-z][a-z0-9]{13}",x) for x in ids)
    assert not any(i in encoded for i in ids)
    assert all(set(p) == {"answer","targets","reason","ambiguity"} and
               type(p["reason"]) is str and p["reason"].strip() and
               (p["ambiguity"] is None or type(p["ambiguity"]) is str and p["ambiguity"].strip())
               for p in reader.values())
    assert set(reader) == set(public["questions"]) == set(derived)
    assert all(set(p["targets"])<=set(public["records"]) for p in reader.values())
    key = {qmap[q["id"]]:{"targets":[rmap[i] for i in q["targets"]],"answer":q["answer"]}
           for q in author["questions"]}
    for label,candidate in [("author",project(key)),("reader",project(reader))]:
        mismatches = [q for q in derived if candidate[q] != derived[q]]
        print(label,"discrepancies",mismatches)
        assert not mismatches
    records = public["records"]
    assert Counter(r["status"] for r in records.values()) == {"partial":35,"conditional":37,"unresolved":8}
    print("Visible status counts",dict(Counter(r["status"] for r in records.values())))
    print("Unique cited labels",len({r for x in derived.values() for r in x["targets"]}))
    breakdown = {}
    for domain in sorted(set(q["domain"] for q in author["questions"])):
        rows = [q for q in author["questions"] if q["domain"]==domain]
        assert Counter(len(q["targets"]) for q in rows) == {0:4,1:4,2:4,3:4}
        paired = defaultdict(list)
        for q in rows:
            paired[q["objective"]].append(q)
        assert all(len(v)==1 or (len(v)==2 and v[0]["note"]!=v[1]["note"] and
                                   v[0]["answer"]!=v[1]["answer"] and
                                   set(v[0]["targets"])!=set(v[1]["targets"])) for v in paired.values())
        counts = {"paired_objectives":sum(len(v)==2 for v in paired.values())}
        for tag,test in [("conditional",lambda r:r["status"]=="conditional"),
                         ("corrected",lambda r:r["reassessed"] and r["status"]!="unresolved"),
                         ("diagnostic",lambda r:r["status"]=="unresolved")]:
            counts[tag] = sum(any(test(records[rmap[i]]) for i in q["targets"]) for q in rows)
        breakdown[domain] = counts
        print(domain,counts)
    clues = flag_clues(public,derived)
    save("calculation.json",{"conventional":derived,"form_diagnostics":clues,"by_field":breakdown})
    print("Process CPU through independent projection and equations",f"{time.process_time():.6f}")

if __name__ == "__main__":
    main()
