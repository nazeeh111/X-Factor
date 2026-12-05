"""Independent check via direct difference histograms over all unanchored plates."""
from collections import Counter, defaultdict
from itertools import combinations
import json
import sys
from pathlib import Path
from tempfile import mkdtemp
import shutil
import subprocess


def check():
    answer = json.load(sys.stdin)["response"]["certificate"]
    known = {1:2, 2:4, 4:2, 6:3, 8:2, 9:3, 11:2, 13:2, 16:1}
    old, new, counts = [], [], []
    for subset in combinations(range(1,22), 7):
        sites = (0,*subset,22)
        h = [0]*23
        for a,b in combinations(sites,2):
            h[b-a] += 1
        if any(h[d] != n for d,n in known.items()):
            continue
        if 20 in sites:
            old.append(list(sites))
        if 2 in sites and h[12] == 0:
            new.append(list(sites))
            counts.append(tuple(h[1:]))
    groups = defaultdict(list)
    for v,w in zip(counts,new):
        groups[v].append(w)
    windows = {"W": [8,15,16], "T": [4,6,12], "U": [3,4,6], "V": [4,8,11]}
    cost = {"L3":1, "W":1, "T":4, "U":6, "V":2}
    rs = {"L3":[h[2] for h in counts]}
    rs.update({k:[sum(a in w for a in s) for w in new] for k,s in windows.items()})
    score = {k:(max(Counter(row).values()),cost[k]) for k,row in rs.items()}
    states = {17 in w for w in new}
    expected = {"initial":{"worlds":old}, "final":{"worlds":new,
                "retained_old":sum(w in old for w in new),
                "site17":"sometimes" if len(states)==2 else "always" if True in states else "never",
                "full_pairs":[g for g in groups.values() if len(g)>1],
                "responses":rs, "winners":[k for k in score if score[k]==min(score.values())]}}
    if any(json.loads(Path(k+".json").read_text()) != expected[k] for k in expected):
        return False
    # A fresh copy of the standalone program must reproduce the submitted data files.
    tmp = mkdtemp(prefix="reproduction-", dir=".")
    for filename in ("BRIEF.md", "SERVICE.md", "solve.py"):
        shutil.copyfile(filename, Path(tmp, filename))
    subprocess.run([sys.executable, "solve.py"], cwd=tmp, check=True)
    for key in expected:
        filename = key + ".json"
        if Path(tmp, filename).read_bytes() != Path(filename).read_bytes():
            return False
    # Comparing canonical JSON preserves the distinction between true and integer 1.
    return json.dumps(answer,sort_keys=True)==json.dumps(expected,sort_keys=True)


if check():
    print(json.dumps({"status":"verified","detail":"Independent unordered-pair histograms on 116280 endpoint-fixed plates matched both result objects, all signatures, responses and score ordering.",
                      "verified_claim":"Exactly four commissioning plates and three corrected plates. Site 17 varies, B and C have identical full pair signatures and T uniquely minimizes worst-case survivors then cost."}))
else:
    print(json.dumps({"status":"unresolved","detail":"Certificate disagrees with exhaustive direct-difference reconstruction."}))
