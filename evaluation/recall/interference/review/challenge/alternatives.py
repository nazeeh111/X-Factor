"""Counterfactuals for the 96 individual reference requirements and 16 absences.
All changes affect independent, disposable data structures in memory.
"""
from collections import Counter
from fractions import Fraction as F
import json
from bank import AMBER,CYAN,ROSE,branch,facts,compare_fact,current,h,CHOICES


def vary(p,raw):
    if p[0]=="lattice":
        yield from (j for j in range(3,22) if j!=raw)
    elif p[0]=="script":
        for i,v in enumerate(raw):
            yield raw[:i]+("V" if v=="C" else "C")+raw[i+1:]
    else:
        for dx in (1,-1,3,9,20,50):
            for i in range(len(raw)):
                trial=raw[:i]+(raw[i]+dx,)+raw[i+1:]
                if min(trial)>3:
                    yield trial


def variants(oracle,run,a):
    aid=a["id"]
    pk,mark,choice,orig,upd=oracle._INPUTS[aid]
    p=oracle._PROFILES[pk]
    key="updated" if upd else "check"
    c=a[key]
    cert=a["certificate"]
    failed=c["status"]=="unresolved"
    raw=branch(p,choice,orig)
    def test(neworig,newupd,newcert):
        # Shadow the one entry, only in the locally imported checker, while rendering.
        row=(pk,mark,choice,neworig,newupd)
        original=oracle._INPUTS
        try:
            oracle._INPUTS={**original,aid:row}
            fresh=oracle.verdict(aid,newcert,True)
            if fresh["status"]!=c["status"] or fresh==c:
                return
            if upd:
                before=oracle.verdict(aid,newcert,False)
                if before["status"]!="partial" or before==fresh:
                    return
                compare_fact(p,mark,choice,branch(p,choice,neworig),newcert,before)
            cmp_raw=branch(p,choice,newupd or neworig)
            try:
                compare_fact(p,mark,choice,cmp_raw,newcert,fresh)
            except AssertionError:
                # Screen out tied peaks, invalid positions or degenerate transcriptions.
                return
            trial=current(run["objective"],{**a,key:fresh})
            return trial
        finally:
            oracle._INPUTS=original
    if failed and not upd:
        if p[0]=="coating":
            choices=[5*r+c+1 for r in range(6-p[1]) for c in range(6-p[2])]
        elif p[0]=="optics":
            choices=range(440,641,50)
        else:
            choices=range(1,51)
        for candidate in choices:
            item=test(orig,upd,candidate)
            if item:
                yield item
        return
    for trial in vary(p,raw):
        if upd:
            item=test(orig,(trial,),cert)
        else:
            if choice and p[0]=="lattice" and not (trial<orig[1] if choice=="lower" else trial>orig[0]):
                continue
            opt=list(orig)
            s=0 if not choice else CHOICES[p[0]][1:].index(choice)
            opt[s]=trial
            if choice and p[0]=="script":
                i=next(i for i,(x,y) in enumerate(zip(*orig)) if x!=y)
                if trial[i]!=raw[i]:
                    continue
                opt[1-s]=trial[:i]+orig[1-s][i]+trial[i+1:]
            try:
                actual,_=facts(p,mark,trial)
            except AssertionError:
                continue
            item=test(tuple(opt),None,actual)
        if item:
            yield item
    if p[0]=="script" and upd and failed:
        # An undisclosed original can vary too. Keep one single-sign amendment.
        for seed in ("V"*7+"C"+"V"*7,"C"*7+"V"+"C"*7,"CCVVCCVCCCVCCVV"):
            old=facts(p,mark,seed)[0]
            for trial in vary(p,seed):
                if set(trial)!={"C","V"}:
                    continue
                item=test((seed,),(trial,),old)
                if item:
                    yield item


def predict_replacement(public,visible,r,item):
    alt={**visible,"records":{**visible["records"],r:item}}
    raw=json.dumps(alt,ensure_ascii=False).encode()
    class Buffer:
        def read_bytes(self):
            return raw
    orig=public.FILE,public.digest
    try:
        public.FILE,public.digest=Buffer(),h(raw)
        return public.solve()
    finally:
        public.FILE,public.digest=orig


def minimum(public,visible,oracle,records):
    third=public.solve()
    tests={q:{} for q,t in third.items() if t["targets"]}
    stale={}
    for r,(run,a) in records.items():
        users={q for q,t in third.items() if r in t["targets"]}
        if not users:
            continue
        if "updated" in a and a["updated"]["status"]!="unresolved":
            before=current(run["objective"],dict(a,updated=a["check"]))
            old_answers=predict_replacement(public,visible,r,before)
            stale[r]=sorted(q for q in users if old_answers[q]["answer"]!=third[q]["answer"])
            assert set(stale[r])==users
        for alt in variants(oracle,run,a):
            assert alt["status"]==visible["records"][r]["status"]
            assert alt.get("assumptions")==visible["records"][r].get("assumptions")
            changed=predict_replacement(public,visible,r,alt)
            for q in list(users):
                if changed[q]["answer"]!=third[q]["answer"]:
                    tests[q][r]=h(json.dumps(alt,sort_keys=True).encode())
                    users.remove(q)
            if not users:
                break
        assert not users,(r,users)
    assert len(tests)==48 and sum(map(len,tests.values()))==96
    assert all(set(w)==set(third[q]["targets"]) for q,w in tests.items())
    assert len(stale)==4
    return {"omission_witnesses":sum(map(len,tests.values())),
            "altered_observations_digest":h(json.dumps(tests,sort_keys=True).encode()),
            "stale_correction_effects":stale}


def absences(public,oracle,records):
    """Find two distinct resulting answers with identical public data per null.
    Explicitly constrain withdrawn and disputed assessments, including details.
    """
    results={}
    def meta(r):
        run,a=records[f"R{r:02d}"]
        pk,mark,choice,orig,upd=oracle._INPUTS[a["id"]]
        return oracle._PROFILES[pk],mark,choice,orig,upd,a
    def fact(r):
        p,m,c,orig,upd,a=meta(r)
        assert a.get("updated",a["check"])["status"]!="unresolved"
        return facts(p,m,branch(p,c,upd or orig))[1]
    def add(i,kind,values):
        assert len(set(map(F,values)))>=2,(i,values)
        results[f"Q{i:02d}"]=(kind,sorted({str(F(x)) for x in values}))
    def absent(i,kind,p,m,readings,calc):
        for r in records:
            v,s,*_=meta(int(r[1:]))
            assert (p,m)!=(v,s)
        add(i,kind,[calc(*facts(p,m,w,True)) for w in readings])
    absent(3,"private",("script","CV","VC"),"neck",("CVCCVVCCVC","CCCCCVCVVV"),lambda k,n:n*(n-1))
    absent(8,"missing",("coating",3,2,False),40,[(u,)+(40,)*24 for u in (45,46)],lambda k,v:abs(fact(57)-v))
    absent(31,"private",("coating",2,2,False),25,[(u,)+(25,)*24 for u in (29,31)],lambda k,v:v-3)
    absent(43,"private",("optics",AMBER,ROSE),2,[(4,6,5,7,u) for u in (9,10)],lambda k,v:8*v)
    absent(45,"missing",("optics",AMBER),5,[(7,8,8,9,u) for u in (12,14)],lambda k,v:fact(37)+v)
    absent(52,"private",("lattice",11,9),-1,(7,9),lambda b,i:b+i)
    absent(53,"missing",("lattice",11,7),-2,(9,13),lambda b,i:fact(50)+fact(27)+i)
    absent(54,"missing",("script","CV","VCV"),"base",("CVVVCCVVCC","VVVVCVVCVV"),lambda k,n:fact(62)*n*fact(79))
    for i,r,calc in [(19,36,lambda k,n:n-1),(27,55,lambda k,v:3*v/4),
                     (40,46,lambda b,i:b+i),(55,76,lambda k,m:12*m/1000)]:
        p,m,c,orig,upd,a=meta(r)
        assert upd and not c and a["updated"]["status"]=="unresolved"
        values=[]
        for x in vary(p,orig[0]):
            try:
                compare_fact(p,m,c,x,a["certificate"],a["updated"])
            except AssertionError:
                continue
            values.append(calc(*facts(p,m,x,True)))
            if len(set(values))>=2:
                break
        add(i,"withdrawn",values)
    for i,r,calc in [(39,29,lambda k,v:fact(6)+v+fact(26)),
                     (47,68,lambda b,n:n+fact(20)),
                     (50,52,lambda k,v:(6*fact(15)+6*fact(11)+9*v)/23),
                     (57,54,lambda k,n:fact(4)*n)]:
        p,m,c,orig,upd,a=meta(r)
        assert not upd and c
        selected=branch(p,c,orig)
        compare_fact(p,m,c,selected,a["certificate"],a["check"])
        if i==57:
            # Keep even the unexposed consonant string fixed. Vary which C is disputed.
            options=(selected[:j]+"V"+selected[j+1:] for j,t in enumerate(selected) if t=="C")
        elif i==47:
            options=(selected+1,selected+3)
        else:
            options=(tuple(v+dx for v in orig[0]) for dx in (1,2))
        values=[]
        for x in options:
            pair=(x,selected) if i in (39,50) else (selected,x)
            assert branch(p,c,pair)==selected
            values.append(calc(*facts(p,m,x,True)))
        add(i,"condition",values)
    assert set(results)=={q for q,t in public.solve().items() if t["answer"] is None}
    counts=Counter(k for k,_ in results.values())
    assert len(counts)==4 and set(counts.values())=={4}
    return {"unsupported_witnesses":dict(counts),"alternate_pairs_digest":h(json.dumps(results,sort_keys=True).encode())}
