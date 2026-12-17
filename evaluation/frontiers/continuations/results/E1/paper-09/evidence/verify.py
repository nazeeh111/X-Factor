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
