import pathlib,itertools,sys,json,subprocess
P=pathlib.Path
source=P("support/frontiers/scheduling")
root=P("support/field-research/ta32")
starts=json.loads((root/"witness.json").read_text())["starts"]
rows=[list(map(int,x.split())) for x in (root/"ta32.txt").read_text().splitlines()]
assert rows.pop(0)==[30,15] and len(rows)==30
ids={}
seq=[]
slots=[[] for _ in range(15)]
for j,a in enumerate(rows):
    assert sorted(a[::2])==list(range(15)) and len(a)==30
    last=0
    for i,(m,d,t) in enumerate(zip(a[::2],a[1::2],starts[j],strict=True)):
        ids[30*m+j]=15*j+i
        assert d>0 and t>=last and t+d<=1783
        last=t+d
        slots[m].append((t,last))
        seq.append(f"{m} {d} {t}")
for slot in slots:
    s=sorted(slot)
    assert all(a[1]<=b[0] for a,b in zip(s,s[1:]))
assert max(b for slot in slots for a,b in slot)==1783
base="\n".join(seq+["0 "*15])+"\n"
existing=[int(x.split()[1]) for x in (source/"certificate.txt").read_text().splitlines()]
pairs={2**a+2**b:(a,b) for a,b in itertools.combinations(range(15),2)}
todo={m:pair for m,pair in pairs.items() if not any(h&m==h for h in existing)}
assert len(todo)==49
if sys.argv[1]=="input":
    print(base,end="")
    for m in todo: print(0,m,1,15)
elif sys.argv[1]=="check":
    seen={}
    for file in sys.argv[2:] or ["evidence/extra.txt"]:
        for row in P(file).read_text().splitlines():
            w,mask,k,r,*nodes=row.split()
            m=int(mask)
            assert w=="0" and m in todo
            if m in seen and len(nodes)>=len(seen[m]): continue
            seen[m]=nodes
    print("New",len(seen),sorted(todo[m] for m in seen),flush=True)
    print("Remaining",len(todo)-len(seen),[(m,todo[m]) for m in todo if m not in seen],flush=True)
    flags=[f"0 {m} {len(tokens)} "+" ".join("-1 -1" if t=="." else " ".join(str(ids[int(q)]) for q in t.split(",")) for t in tokens) for m,tokens in sorted(seen.items())]
    for H in [1782,1783]:
        subprocess.run(["./build/check"],input=f"{H} {len(seen)}\n"+base+"\n".join(flags)+"\n",text=True,check=True)
