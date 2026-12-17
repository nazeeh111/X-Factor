from setup import rows, prior, missing, pairs, payload, replay
from pathlib import Path
cases=replay.read_proof(Path('evidence/proof.txt').read_text(),rows)
assert all(w==0 and m in missing for w,m in cases)
print('New',len(cases),sorted(missing[m] for w,m in cases),flush=True)
print('Unresolved',len(missing)-len(cases),[p for m,p in missing.items() if (0,m) not in cases],flush=True)
for h in (1782,1783):
    lines=[f'{h} {len(cases)}\n',payload]
    for (w,m),nodes in cases.items():
        lines.append(f'{w} {m} {len(nodes)} '+' '.join(f'{a} {b}' for a,b in nodes)+'\n')
    Path(f'build/{h}').write_text(''.join(lines))
