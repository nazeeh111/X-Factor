from pathlib import Path
from itertools import combinations
import sys
folder=Path('support/frontiers/scheduling')
sys.path.insert(0,str(folder))
import replay
rows=replay.data()
payload=replay.validate(rows)+'0 '*15+'\n'
old=replay.read_proof((folder/'certificate.txt').read_text(),rows)
pairs={p:(1<<p[0])|(1<<p[1]) for p in combinations(range(15),2)}
uncovered={p:m for p,m in pairs.items() if not any((s&m)==s for _,s in old)}
print('uncovered initially',len(uncovered),sorted(uncovered),flush=True)
assert len(uncovered)==49
if 'prepare' in sys.argv:
    Path('build/input').write_text(payload+''.join(f'0 {m} 2 15\n' for m in uncovered.values()))
else:
    cases=replay.read_proof(Path('evidence/added.txt').read_text(),rows)
    assert all(w==0 and m in uncovered.values() for (w,m) in cases)
    for H in [1782,1783]:
        replay.check('./build/check',payload,cases,H)
    print('New',len(cases),[p for p,m in uncovered.items() if (0,m) in cases])
    print('Remaining',[p for p,m in uncovered.items() if (0,m) not in cases])
    key=max(cases,key=lambda k:len(cases[k]))
    leaf=(-1,-1)
    replay.check('./build/check',payload,{key:[leaf]},1782,'unsupported leaf')
    replay.check('./build/check',payload,{key:[(0,1),leaf,leaf]},1782,'invalid split')
    replay.check('./build/check',payload,{key:cases[key][:-1]},1782,'bad tree length')
    print('All negative controls passed.')
    if 'write' in sys.argv:
        new=[p for p,m in uncovered.items() if (0,m) in cases]
        rem=[p for p,m in uncovered.items() if (0,m) not in cases]
        report=Path('report.md')
        body=report.read_text().split("## Verified result")[0].replace('Work in progress. No new exclusions claimed until the verification above succeeds. The two-order question remains open.','')
        body+='\n## Verified result\n\n'
        body+=f'I verified {len(new)} additional fixed pairs, bringing the total to {56+len(new)} of 105. The following zero-based pairs admit no schedule strictly below 1783 retaining both posted orders. Since the posted schedule is feasible, the optimum under each of these restrictions is exactly 1783.\n\n'
        body+=', '.join(map(str,new))+'.\n\n'
        body+=f'The {len(rem)} remaining pairs are unresolved in this accounting.\n\n'+', '.join(map(str,rem))+'.\n\n'
        body+='Both the horizon 1782 refutations and horizon 1783 feasible paths passed the supplied checker. On the longest tree, replacing the whole tree by a leaf, inserting a split across machines, and truncating the last node each caused the expected rejection. No shorter global witness was found. The global upper bound remains 1783. The general two-order question remains open.\n'
        report.write_text(body)
