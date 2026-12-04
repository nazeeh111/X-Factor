"""Differential controls on smaller cubes, independent of all study investigators."""
from collections import Counter
from pathlib import Path
import json
import tempfile
from grade import exact_histogram, global_path, grade, read

root = Path(__file__).resolve().parent
binary = root/'enumerate'
incumbent = read(root.parent/'packet'/'incumbent.json')['transitions']
assert global_path(incumbent) == 191
assert sorted(Counter(incumbent).values(), reverse=True) == [39,38,35,29,26,9,9,4,2]

def brute(prefix, dim):
    counts = Counter()
    def visit(seq):
        live = False
        for bit in range(dim):
            child = seq + [bit]
            try:
                global_path(child,dim)
            except ValueError:
                continue
            live = True
            visit(child)
        if not live:
            counts[str(len(seq))] += 1
    visit(prefix)
    return counts

for dim in range(1,5):
    for prefix in ([], [0], list(range(dim))):
        assert brute(prefix,dim) == exact_histogram(binary,prefix,dim,30)
hist=exact_histogram(binary,incumbent,9,30)
assert hist=={'191':1}, hist
with tempfile.TemporaryDirectory() as d:
    path = Path(d)/'test.json'
    good={'transitions':incumbent,'rooted':{'prefix_edges':191,'upper_edges':191,'terminal_histogram':hist}}
    path.write_text(json.dumps(good))
    assert grade(path,incumbent,binary,30)['rooted']['status']=='verified'
    good['rooted']['terminal_histogram']['191']+=1
    good['transitions']=[0,1,0]
    path.write_text(json.dumps(good))
    invalid=grade(path,incumbent,binary,30)
    assert invalid['rooted'] is None and invalid['path_edges'] is None and len(invalid['diagnostics'])==2
print("passed all 12 independent small-cube enumeration comparisons, original coordinate histogram, 191-edge incumbent check, and deliberately wrong claims")
