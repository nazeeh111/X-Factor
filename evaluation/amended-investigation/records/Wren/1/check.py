"""Independent difference-set check of the revised certification. Run python3 -B -S check.py."""
from itertools import combinations
from collections import Counter
from pathlib import Path
import json
import time

start = time.monotonic()
layout = json.loads(Path('layout.json').read_text())
answer = json.loads(Path('answer.json').read_text())
target = answer['revised']
pads = layout['pads']
colors = {int(p): color for p, color in layout['feeders'].items()}
winners = []
threshold = target['aperture']
for xs in combinations(pads, layout['receivers']):
    scores = {}
    for f in 'ABCD':
        kept = [x for x in xs if colors[x] != f]
        lags = {abs(b-a) for a,b in combinations(kept,2)}
        score = next(i-1 for i in range(1,max(pads)-min(pads)+2) if i not in lags)
        if score < threshold:
            break
        scores[f] = score
    else:
        assert min(scores.values()) == threshold, (xs, scores)
        winners.append(xs)
        if list(xs) == target['pads']:
            assert scores == target['by_outage']
assert tuple(target['pads']) in winners
assert len(winners) == target['optimal_designs']
counts = Counter(x for xs in winners for x in xs)
assert [counts[p] for p in pads] == target['incidences']
for xs in winners:
    print(*xs)
print(f'Independent full check {time.monotonic()-start:.3f} s')
