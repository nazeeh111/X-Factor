import sys
from pathlib import Path
from itertools import combinations
root=Path("support/frontiers/scheduling")
sys.path.insert(0,str(root))
from replay import data, validate, read_proof, check, require
rows=data()
payload=validate(rows)+"0 "*15+"\n"
old=read_proof((root/"certificate.txt").read_text(),rows)
pairs={(1<<a)|(1<<b):(a,b) for a,b in combinations(range(15),2)}
todo={k:v for k,v in pairs.items() if not any((m & k)==m for w,m in old)}
require(len(todo)==49,"baseline mismatch")
if sys.argv[1:]==['inputs']:
    print("Open",list(todo.values()))
    Path('build/base').write_text(payload)
    Path('build/jobs').write_text("".join(f"0 {m} 4 15\n" for m in todo))
else:
    cases=read_proof(Path("evidence/trees.txt").read_text(),rows)
    require(all(w==0 and m in todo for w,m in cases),"old or ineligible")
    print("New",len(cases),[todo[m] for w,m in cases])
    print("Remaining",[pair for m,pair in todo.items() if (0,m) not in cases])
    for h in [1782,1783]:
        check("build/check",payload,cases,h)
    key=max(cases,key=lambda k:len(cases[k]))
    check("build/check",payload,{key:[(-1,-1)]},1782,"unsupported leaf")
    check("build/check",payload,{key:cases[key][:-1]},1782,"bad tree length")
    print("Rejected unsupported root and truncated tree")
