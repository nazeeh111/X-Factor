"""Earlier finite survey. Print observed feasible histograms in a central part of population space."""
import itertools,json
from pathlib import Path
from check import measure
d=json.loads(Path('previous.json').read_text())
anchor=[4,4,3,5,6,3,2,4,4,3]
samples=[]
for changes in itertools.product((-1,0,1),repeat=8):
    lower=[v+dv for v,dv in zip(anchor[:4],changes[:4])]
    upper=[v+dv for v,dv in zip(anchor[5:9],changes[4:])]
    h=lower+[d['count_low']-sum(lower)]+upper+[d['count_total']-d['count_low']-sum(upper)]
    try: score=measure(d,h)
    except ValueError: continue
    samples.append((score,h))
samples.sort()
print(json.dumps({'tested':3**8,'accepted':len(samples),'witnesses':[samples[0][1],samples[-1][1]],'attained':[samples[0][0],samples[-1][0]]},indent=2))
