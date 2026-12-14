"""Regrade all normalized packets and compare the four rotated reader orders."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
from statistics import median
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from grade import assess,catalogue,dump,ensure,summary


READERS=("notes","weighted","current","lexical")
ORDERS=("0132","1203","2310","3021")
HISTORICAL={
    "packets.json":"e4176e7aba963cc51109b0d07e6ab2cb0edceb21765a0097acf59b27e4fc9d43",
    "counts.json":"6a3be985913213eaa8e38f481e7360f994356d4ec87579016777c08d48243fca",
    "times.json":"4fc29c031442cd418d861795c15f6f80edefe032fa6676a82e61f35887395af4",
}


def read(p,digest=None):
    b=p.read_bytes()
    ensure(digest is None or sha256(b).hexdigest()==digest,"Changed "+p.name)
    return json.loads(b)


def questions():
    root=HERE/"cases"
    seal=(root/"SHA256SUMS").read_bytes()
    ensure(sha256(seal).hexdigest()==(HERE/"commitment.sha256").read_text().split()[0]
           =="6fe3ca5c07d21e4379109e567f59c680401ce04066ce3ec679dc79b9681c7598","Cases changed")
    for line in seal.decode().splitlines():
        expected,name=line.split("  ")
        ensure(sha256((root/name).read_bytes()).hexdigest()==expected,"Modified case "+name)
    data=read(root/"catalogue.json")
    answers=read(HERE/"review/predictions.json","126dfa9ea0495c916354934e0a4ff8c0dcdcf4cca6dd90c92248a1ff0dce1a6f")
    qs=data["questions"]
    ensure(len(qs)==len(answers)==64,"Question count")
    second=[dict(q,targets=answers[q["id"]]["targets"]) for q in qs]
    ensure(all(sorted(q["targets"])==sorted(r["targets"]) for q,r in zip(qs,second)),
           "Independent assignments differ")
    return qs,second,catalogue(data)


def grade_rows(questions,packets,key):
    return [assess(q,p,key) for q,p in zip(questions,packets,strict=True)]


def timings(time,qs,records):
    ensure(time["dry"] is False and time["versions"]==read(HERE/"pins.json"),"Reader versions")
    measures={label:[] for label in READERS}
    expected=[(rep,READERS[int(j)]) for rep,order in enumerate(ORDERS) for j in order]
    for (rep,label),row in zip(expected,time["measurements"],strict=True):
        ensure((row["rep"],row["label"])==(rep,label),"Order or missing reader")
        logs=row["logs"]
        ensure(len(logs)==len(qs) and all(type(t[k]) is int and t[k]>0 for t in logs
                                          for k in ("cpu_ns","wall_ns","packet_bytes")),
               "Missing query measurements")
        seconds=row["elapsed_s"]
        inner=sum(v["wall_ns"] for v in logs)*1e-9
        ensure(inner<=seconds and isfinite(seconds),"Unaccounted elapsed time")
        measures[label].append([sum(v["cpu_ns"] for v in logs)*1e-6,inner,seconds-inner,
                                sum(v["packet_bytes"] for v in logs)])
    result={}
    for label,blocks in measures.items():
        cpu,wall,rest,size=(median(col) for col in zip(*blocks))
        ensure(all(x[3]==size for x in blocks),"Different output budget on repeat")
        hits=sum(r["complete"] for r in records[label] if r["targets"])
        result[label]=(f"{cpu:.1f}",f"{wall:.3f}",f"{rest:.3f}",int(size),
                       f"{cpu/hits:.2f}" if hits else "—")
    return result


def show(qs,records,time,cost):
    out=["# Evidence recovery on the third catalogue","",
         "Both keys gave the same targets on 64 questions. The 56 positive questions require "
         "77 references to 44 distinct shared attempts. Eight questions require abstention. "
         "All grades use the current verified record or diagnostic as specified in the key. "
         "First and Complete require full provenance. Position and Located forgive only missing "
         "request and recheck locators. Pairs require both note-dependent answers to be complete. "
         "Unsafe flags a contaminated or malformed packet, even with a correct first result.",""]
    def table(columns,rows):
        out.append("| "+" | ".join(columns)+" |")
        out.append("|"+" --- |"*len(columns))
        for row in rows:
            ensure(len(columns)==len(row),"Table columns")
            out.append("| "+" | ".join(str(v) for v in row)+" |")
        out.append("")
    def totals(label,mask):
        items=[(q,r) for i,(q,r) in enumerate(zip(qs,records[label],strict=True)) if mask(i)]
        values=summary(*zip(*items))
        return [values[k] for k in ("first","complete","position","locations","references",
                                    "matched","abstained","unsafe")]
    columns=["First","Complete","Position","Located","References","Pairs","Abstained","Unsafe"]
    table(["Reader",*columns],[(name,*totals(name,lambda i:True)) for name in READERS])
    out.extend(["## Paired differences","",
        "Each cell counts wins, ties and losses on positive questions, in that order. "
        "One attempt can support several answers. Repetitions are timing blocks only.",""])
    def matched(left,right,metric):
        pairs=[(a[metric],b[metric]) for a,b in zip(records[left],records[right],strict=True)
               if a["targets"]]
        return " / ".join(str(sum((x>y)-(x<y)==i for x,y in pairs)) for i in (1,0,-1))
    contrasts=[("current","notes"),("weighted","notes"),("current","weighted"),("lexical","current")]
    table(["Reader","Against","First","Complete","Located","References"],
          [(a,b,*(matched(a,b,k) for k in ("first","complete","locations","references"))) for a,b in contrasts])
    for drop,title in ((False,"Per discipline"),(True,"Omitting each discipline")):
        out.extend(["## "+title,""])
        rows=[]
        for d in sorted({q["domain"] for q in qs}):
            def select(i):
                return (qs[i]["domain"]==d)!=drop
            n=sum(bool(q["targets"]) for i,q in enumerate(qs) if select(i))
            for name in READERS:
                rows.append((d,name,n,*totals(name,select)))
        table(["Omitted" if drop else "Subject","Reader","Positive",*columns],rows)
    out.extend(["## Metered costs","",
        f'Preparing all readers and histories took {time["build_wall_s"]:.2f} s wall and '
        f'{time["build_child_cpu_s"]:.2f} s child CPU. The table gives medians over four '
        '64-question blocks. Other wall time includes interpreter startup, input, output and shutdown. '
        'CPU per complete set charges every query, including misses and negative controls. '
        'Bytes count normalized packets before replacing random request identifiers. '
        'The experiment used no inference calls.',''])
    table(["Reader","Query CPU ms","Query wall s","Other wall s","Bytes","CPU ms per complete set"],
          [(label,*cost[label]) for label in READERS])
    out.extend(["## Each question","",
        "F denotes a valid first choice, C denotes a complete set or a correct abstention. "
        "The number gives the count of strictly located target records. An exclamation mark "
        "denotes a content or eligibility failure. See [raw packets](measurements/packets.json) "
        "for every statement and source.",""])
    def cell(r):
        return (("F" if r["first"] else "–")+("C" if r["complete"] else "–")+
                " "+str(r["references"])+("!" if r["unsafe"] else ""))
    table(["Question","Discipline","Targets",*READERS],
          [(q["id"],q["domain"],len(q["targets"]),*(cell(records[n][i]) for n in READERS))
           for i,q in enumerate(qs)])
    return "\n".join(out)


def regrade(folder):
    qs,second,key=questions()
    original=HERE/"measurements"
    frozen={name:read(original/name,h) for name,h in HISTORICAL.items()}
    packets=read(folder/"packets.json")
    ensure(set(packets)==set(READERS) and dump(packets)==dump(frozen["packets.json"]),"Packets differ")
    records={label:grade_rows(qs,rows,key) for label,rows in packets.items()}
    ensure(records=={label:grade_rows(second,rows,key) for label,rows in packets.items()},"Reader key disagreement")
    counts={label:summary(qs,items) for label,items in records.items()}
    ensure(dump(counts)==dump(read(folder/"counts.json"))==dump(frozen["counts.json"]),"Scores differ")
    if folder!=original:
        timings(read(folder/"times.json"),qs,records)
    times=frozen["times.json"]
    return show(qs,records,times,timings(times,qs,records))


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--repeat",type=Path,default=HERE/"measurements")
    cli.add_argument("--check",action="store_true")
    args=cli.parse_args()
    result=regrade(args.repeat)
    if args.check:
        ensure(result==(HERE/"results.md").read_text(),"Changed result tables")
        print("All packets, both keys, four orders and summaries agree.")
    else:
        print(result,end="")
