"""Check second-reader examples, stress alternate readings, quantify score effects."""
import resource
import runpy
import sys
import time
from collections import Counter
from fractions import Fraction as F

if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__):
    raise SystemExit("Use python3 -IBS")
cap = resource.getrlimit(resource.RLIMIT_CPU)[1]
resource.setrlimit(resource.RLIMIT_CPU, (30 if cap == resource.RLIM_INFINITY else min(30, cap), cap))

w = runpy.run_path("witness.py")
e,f = w["e"],w["f"]
tables,answers,facts,slot = w["tables"],w["answers"],w["facts"],w["slot"]
qid,press,moments,fixed,music = w["qid"],w["press"],w["moments"],w["fixed"],w["music"]
reader = e["read"]("predictions.json")
question_map = {v:k for k,v in e["flatten"](f["cases"])[2].items()}

def preserve(k,d):
    assert w["compare"](k,d)[0]==facts

def log(service,waits,idle):
    n = len(service)
    delay = [0]+list(waits)+[0]*(n-len(waits)-1)
    starts = [sum(service[:j]) for j in range(n)]
    starts[-1] += idle
    jobs = tuple((starts[j]-delay[j],s) for j,s in enumerate(service))
    assert press(jobs)[1]==starts
    return jobs

def check_reader():
    labels = {qid(q) for q in (1,5,12,14,16,37,38,49,50,58,64)}
    assert {q for q,x in reader.items() if x["ambiguity"] is not None}==labels
    levels = {
        "pa":[(27,22,3,2,18,16),(28,21,1,4,19,15)],
        "ph":[(92,119,68,15,4,5,1,2,1),(76,151,28,39,3,1,2,2,1)],
        "pc":[(18,15,5,13,14,14,3,3),(19,13,5,15,13,14,3,3)]
    }
    for k,vectors in levels.items():
        for row in vectors:
            preserve(k,(tables[k][0],row+(0,)*(9-len(row))))
    assert [F(row[2],moments(1,row)["Z"]) for row in levels["pa"]]==[F(3,88),F(1,88)]
    assert [moments(2,row)["E"] for row in levels["ph"]]==[748,620]
    assert [moments(1,row)["K"] for row in levels["pc"]]==[84,80]
    jobs = {
        "el":[log([5]+[3]*5+[2]*7,d,6) for d in [(4,4,4,4,1),(4,4,4,3,1,1)]],
        "et":[log([3]*9+[2]*3,d,5) for d in [(2,2,2,2,3,3),(2,4,2,2,2,2)]],
        "ec":[log([3]*8+[2]*2,[d]*5,3) for d in [1,2]]
    }
    for k,logs in jobs.items():
        for d in logs:
            preserve(k,d)
    assert [F(press(d)[0]["W"],len(d)-press(d)[0]["I"]) for d in jobs["el"]]==[F(17,5),F(17,6)]
    assert [w["queue_peak"](d) for d in jobs["et"]]==[1,2]
    assert [press(d)[0]["W"] for d in jobs["ec"]]==[5,10]
    for k,a,b in [("mk",23,12),("mw",20,9)]:
        left = Counter(dict(tables[k]))
        left.update([a])
        right = Counter(dict(tables[k]))
        right.update([a-b,b])
        l,r = tuple(left.items()),tuple(right.items())
        preserve(k,l)
        preserve(k,r)
        assert fixed(r,b)-fixed(l,b)==b
        assert sum(n*c for n,c in l)==sum(n*c for n,c in r)
    for counts in [(3,16,20,45,30,32,30),(13,6,20,35,30,32,40)]:
        periods = [1,2,4,5,6,8,10]
        assert all(c%d==0 for c,d in zip(counts,periods))
        preserve("mo",tuple((d,c//d) for c,d in zip(counts,periods)))
    assert 2*facts[22]==14 and facts[3]**2==256 and facts[74]==46
    print("Verified all 11 additional reader examples and expressions on conventional readings.")

def performances(c,minimum,total):
    return sum(n*c[total-j] for j,n in c.items() if minimum<=j<=total-minimum)

def alternate_readings():
    examples = {}
    for q,k,minimum,total,new in [(7,"vl",6,13,[F(13,2)]),(46,"vs",6,13,[F(13,2)]),
                                  (11,"vs",7,16,[F(15,2),F(17,2)]),
                                  (21,"vl",7,16,[F(15,2),F(17,2)])]:
        c = music(tables[k])
        x = performances(c,minimum,total)
        c.update(new)
        assert all(c[t]==facts[i] for t,i in slot[k].items())
        y = performances(c,minimum,total)
        assert str(x)==answers[qid(q)]["answer"] and y-x==len(new)
        examples[qid(q)] = dict(assumption="Whole pulses",extra_lengths=list(map(str,new)),
                                possible=[str(x),str(y)])
    jobs = tables["el"]
    altered = list(jobs)
    for i,offset in [(1,F(1,2)),(2,-F(1,2))]:
        r,s = jobs[i]
        altered[i] = (r+offset,s)
    preserve("el",tuple(altered))
    def time_average(trace):
        summary,_,finishes = press(trace)
        t = summary["T"]
        return F(sum(r<=tick<end for (r,_),end in zip(trace,finishes) for tick in range(t)),t)
    assert time_average(jobs)==F(51,40) and time_average(altered)==F(5,4)
    examples["Q59"] = dict(assumption="All events at tick boundaries",possible=["51/40","5/4"])
    # Q09 alternative 'by' rather than 'on'. Change two 3-cycles in place
    # of one 6-cycle, preserving all released counts and the total size.
    orig = tables["mo"]
    d = Counter(dict(orig))
    d.update({3:2,6:-1})
    alt = tuple(sorted(d.items()))
    preserve("mo",alt)
    by = lambda t: facts[45]*sum(n*c for n,c in t if n<=5)
    assert by(alt)-by(orig)==6*facts[45]
    examples["Q09"] = dict(assumption="At specified click, earlier visits allowed",
                            by_deadline=[str(by(orig)),str(by(alt))])
    # A capacity reading of Q40 leaves durations below six unconstrained.
    c = music(tables["vl"])
    eligible = sum(n for t,n in c.items() if 2*t+1<=17)
    assert eligible==70
    c[5] += 1
    assert all(c[t]==facts[i] for t,i in slot["vl"].items())
    assert sum(n for t,n in c.items() if 2*t+1<=17)==71
    examples["Q40"] = dict(assumption="Fill exactly",at_most=["70","71"])
    examples["Q19"] = dict(assumption="Passage denotes an entire folio realization",
                            if_excerpt="No mapping from complete paths to excerpts is supplied.")
    print("Reading sensitivity",examples)
    return examples

def full_credit(response,truth,delivered,valid=True):
    if not valid or set(response)!={"answer","targets"}:
        return False
    if response["answer"]!=truth["answer"] or type(response["targets"]) is not list:
        return False
    labels = response["targets"]
    if not all(type(x) is str for x in labels) or len(set(labels))!=len(labels):
        return False
    return set(labels)==set(truth["targets"]) and set(labels)<=delivered

def check_scores(examples):
    blank = dict(answer=None,targets=[])
    for q,item in answers.items():
        refs = item["targets"]
        seen = set(refs)
        assert full_credit(item,item,seen)
        assert not full_credit(item,item,seen,False)
        assert not full_credit(dict(item,answer=""),item,seen)
        assert not full_credit(dict(item,targets=refs+["R00"]),item,seen|{"R00"})
        assert full_credit(dict(item,targets=refs[::-1]),item,seen)
        if refs:
            assert not full_credit(item,item,seen-{refs[0]})
            assert not full_credit(dict(item,targets=refs+[refs[0]]),item,seen)
            assert not full_credit(dict(item,answer="0"+item["answer"]),item,seen)
    assert sum(full_credit(blank,t,set()) for t in answers.values())==16
    variants = {}
    groups = {"half_pulses":[7,11,21,46],"off_grid":[59],"time_units":[7,11,21,46,59],
              "passage":[19],"capacity":[40],"deadline":[9],"all_stresses":[7,9,11,19,21,40,46,59]}
    for name,indices in groups.items():
        changes = {qid(q):blank for q in indices}
        variant = {**answers,**changes}
        baseline = sum(full_credit(blank,t,set()) for t in variant.values())
        conventional = sum(full_credit(answers[q],t,set(answers[q]["targets"])) for q,t in variant.items())
        assert baseline==16+len(indices) and conventional==64-len(indices)
        variants[name] = {"replace_for_this_sensitivity_only":changes,"all_null":baseline,
                          "conventional_answers_if_delivered":conventional,
                          "largest_possible_paired_delta_change_per_128":4*len(indices)}
        print(name,"full-credit examples per 64",baseline,conventional)
    e["save"]("sensitivity.json",{"status":"Post-key stress tests only. Preserve both committed keys.",
             "examples":examples,"original_question_ids":{q:question_map[q] for q in examples},
             "variants":variants})

if __name__=="__main__":
    check_reader()
    check_scores(alternate_readings())
    print("Process CPU through interpretation and scoring tests",f"{time.process_time():.6f}")
