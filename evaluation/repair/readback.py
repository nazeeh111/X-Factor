"""Measure the price of the claim detail used during a real two-input repair."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import process_time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from experiment import Ledger, confirm, encoded, extract, fill, observations, require, spent, clock
from measure import FIELDS, inputs

# Keep the statement and its scope verbatim. A consumer can open the full trace by attempt.
def select(full, *, receipts):
    fields = {k:v for k,v in full.items() if k!="findings"}
    fields["counts"]=Counter(r["state"] for r in full["findings"])
    findings=[]
    for r in full["findings"]:
        if r["state"]!="current":
            continue
        if receipts:
            findings.append(r)
        else:
            findings.append({k:v for k,v in r.items() if k not in
                             {"certificate_sha256","dependency_sha256","claim_sha256","request_id","evidence_sha256"}})
    return dict(fields,findings=findings)


class Reader(Ledger):
    def __init__(self, path, encoder, field, nodes, native):
        super().__init__(path)
        self.field=field
        self.nodes=nodes
        self.encoder=encoder
        self.native=native
        self.counts={}
        self.overhead=0

    def observe(self,label,value,compact=False):
        raw=json.dumps(value,ensure_ascii=False,indent=None if compact else 2,
                       separators=(",",":") if compact else None)+"\n"
        row=self.counts.setdefault(label,Counter())
        row["bytes"]+=len(raw.encode())
        row["reads"]+=1
        if self.encoder:
            row["tokens"]+=len(self.encoder.encode_ordinary(raw))

    def call(self, action, *args):
        use_claims=self.native and action in ("trace","retest")
        full=super().call(action,*args,*(["--claims"] if use_claims else []))
        start=process_time()
        try:
            if action not in ("retest","trace"):
                self.observe("other",full)
                return full
            if use_claims:
                self.observe("claims",full)
                require(full["counts"].get("current",0)==len(full["findings"]), "Wrong number of current rows")
                require(all(r["state"]=="current" for r in full["findings"]), "Inactive conclusion")
                return full
            self.observe("full",full)
            self.observe("minified",full,True)
            expected=extract(full,self.field,self.nodes)
            for label in ("current","claims"):
                view=select(full,receipts=label=="current")
                self.observe(label,view)
                require(extract(view,self.field,self.nodes)==expected,"Changed supported values")
                require(sum(view["counts"].values())==len(full["findings"]), "Wrong coverage")
            return view
        finally:
            self.overhead+=process_time()-start


def compare(folder,field,case,reference,brief,compute,checker,encoder,native):
    start=clock()
    d=folder/"original"
    nodes=case["nodes"]
    original=observations(case,"00")
    ledger=Ledger(d)
    ledger.install(field,case,original,checker,brief)
    fill(ledger,field,nodes,original,compute)
    initial=confirm(ledger,field,nodes,reference["00"])
    history=encoded(ledger.state()["history"])
    del original,ledger
    ledger=Reader(d,encoder,field,nodes,native)
    current=observations(case,"11")
    ledger.refresh(current)
    state=ledger.call("retest")
    added=fill(ledger,field,nodes,current,compute,state)
    result=confirm(ledger,field,nodes,reference["11"])
    require(encoded(ledger.state()["history"][:len(nodes)])==history,"History changed")
    count=ledger.counts
    emitted=count["claims" if native else "full"]
    require(emitted["reads"]==3 and
            count["other"]["bytes"]+emitted["bytes"]==ledger.returned,"Incomplete accounting")
    return dict(field=field,digest=result,initial=initial,rechecked=state["rechecked"],added=added,
                counters=count,cost=spent(start),measurement_cpu=round(ledger.overhead,6))


def check_archive(bank):
    """The projected and integrated readers ran separately with the same corrected data."""
    from audit import ADDED, RESTORED
    def data(name):
        return [json.loads(s) for s in (HERE/name).read_text().splitlines()]
    for field,a,b in zip(FIELDS,data("projected.jsonl"),data("integrated.jsonl"),strict=True):
        for row in (a,b):
            require(row["field"]==field and row["added"]==ADDED[field]
                    and row["rechecked"]==RESTORED[field]+[4,5], "Wrong repair")
            for version,column in (("00","initial"),("11","digest")):
                require(row[column]==sha256(encoded(bank[field][version])).hexdigest(), "Wrong answer")
            for k,v in row["counters"].items():
                require(v["reads"]==(row["added"]+1 if k=="other" else 3)
                        and all(type(n) is int and n>0 for n in v.values()), "Incomplete costs")
        x,y=a["counters"],b["counters"]
        require(set(x)=={"full","current","claims","minified","other"}
                and set(y)=={"claims","other"}, "Unexpected views")
        require(all(x[k]["bytes"]==y[k]["bytes"] for k in y),"Different wire length")
        full=x["full"]["bytes"]
        current=y["claims"]["bytes"]
        require(2*current<=full and 100*(current+y["other"]["bytes"])<=85*(full+x["other"]["bytes"]),
                "Size gate failed")
        print(field, full, x["minified"]["bytes"], x["current"]["bytes"], current,
              *[v[k]["bytes"]+v["other"]["bytes"] for v,k in ((x,"full"),(y,"claims"))],
              *[v[k]["tokens"]+v["other"]["tokens"] for v,k in ((x,"full"),(y,"claims"))])


if __name__=="__main__":
    bank,answers,brief=inputs(HERE/"cases",HERE/"replication")
    sys.path.insert(0,str(HERE/"cases"))
    from compute import answer
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--tokens",action="store_true")
    parser.add_argument("--native",action="store_true",help="Run the released --claims reader instead of the development projections")
    parser.add_argument("--check",action="store_true",help="Verify the archived measurements")
    args=parser.parse_args()
    if args.check:
        check_archive(answers)
        sys.exit(0)
    encoder=None
    if args.tokens:
        import tiktoken
        encoder=tiktoken.get_encoding("o200k_base")
    for field in FIELDS:
        with TemporaryDirectory() as home:
            result=compare(Path(home).resolve(),field,bank[field],answers[field],brief,
                           answer,HERE/"replication/independent.py",encoder,args.native)
            require(result["digest"]==sha256(encoded(answers[field]["11"])).hexdigest(), "Wrong repair digest")
            print(json.dumps(result,sort_keys=True),flush=True)
