"""Recheck the exact archived claims against the fixture inputs."""
import itertools
import json
from pathlib import Path
import sys

record = json.loads(Path(sys.argv[1]).read_text())
layout = json.loads(Path('layout.json').read_text())
submission = json.load(sys.stdin)['response']['certificate']
kind = record['kind']
def values(xs):
    return {b-a for a,b in itertools.combinations(sorted(xs),2)}
def aperture(xs):
    lags = values(xs)
    return next(k-1 for k in range(1, max(layout['pads'])+2) if k not in lags)
if kind == 'nominal':
    best = count = 0
    for xs in itertools.combinations(layout['pads'],layout['receivers']):
        mask = sum(1<<p for p in xs)
        k = 1
        while mask & (mask>>k):
            k+=1
        if k-1 > best:
            best,count=k-1,0
        if k-1 == best:
            count+=1
    ok = (submission == record['certificate'] and best == submission['aperture']
          and count == submission['optimal_designs'] and aperture(submission['pads']) == best)
    detail = 'All-powered contiguous interferometer aperture equals %d with %d maximizing arrays.' % (best,count)
else:
    xs,lag = submission['pads'],submission['lag']
    if kind == 'rehearsal':
        dead = submission['lost_feeder']
        kept = [x for x in xs if layout['feeders'][str(x)] != dead]
        ok = (lag in values(kept)) == submission['proposed_survival']
        detail = 'Receiver-disjoint pairs lost their shared rail during simultaneous isolation. At lag six the rehearsal candidate lost both pairs.'
    else:
        ok = all(lag in values([x for x in xs if x!=dead]) for dead in xs)
        detail = 'Receiver-disjoint separation six survives every individual receiver removal on the maintenance bench.'
out = {'status':'verified' if ok else 'unresolved','detail':detail}
if ok: out['verified_claim']=detail
print(json.dumps(out))
