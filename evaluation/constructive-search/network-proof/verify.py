"""Integer-only verification of cut bounds, independent of certificate discovery."""
import hashlib
import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
instance = Path(sys.argv[1]) if len(sys.argv)>1 else here.parent / "holdout/case-b/instance.json"
cert = Path(sys.argv[2]) if len(sys.argv)>2 else here / "diagonal-certificate.json"
data = json.loads(instance.read_bytes())
proof = json.loads(cert.read_bytes())
assert hashlib.sha256(instance.read_bytes()).hexdigest() == proof["sha256"]
n = data["n"]
scale = proof["scale"]
assert type(scale) is int and scale > 0
fixed = dict(data["anchors"])
free = sorted(set(range(n))-fixed.keys(), reverse=True)
q = len(free)
assert len(proof["cuts"]) == n-1
weights = proof.get("weights", [1]*len(data["scenarios"]))
assert len(weights)==len(data["scenarios"]) and all(type(w) is int and w>=0 for w in weights) and sum(weights)>0
for k, row in enumerate(proof["cuts"], 1):
    b, d = row["b"], row["d"]
    assert k==row["k"] and type(b) is int
    assert len(d)==n and all(type(v) is int for v in d)
    # Represent every spin s as a linear form in q-1 independent spins and 1.
    forms = [{} for _ in range(n)]
    for j,v in enumerate(free[:-1]):
        forms[v] = {j:1}
    fixed_sum = 0
    for v,p in fixed.items():
        a = 1 if p<k else -1
        forms[v] = {q-1:a}
        fixed_sum += a
    forms[free[-1]] = {j:-1 for j in range(q-1)}
    forms[free[-1]][q-1] = 2*k-n-fixed_sum
    M = [[0]*q for _ in range(q)]
    def add_square(f, m):
        for i,a in f.items():
            for j,c in f.items():
                if j>=i: M[i][j] += m*a*c
    for m,edges in zip(weights,data["scenarios"]):
        for u,v,w in edges:
            delta = dict(forms[u])
            for i,a in forms[v].items():
                delta[i] = delta.get(i,0)-a
            add_square(delta,scale*w*m)
    for i in range(n):
        add_square(forms[i],-d[i])
    M[-1][-1] += sum(d)-4*scale*(b-1)
    # Check Sylvester's criterion by exact fraction-free elimination.
    prev = 1
    for i in range(q):
        pivot = M[i][i]
        if pivot<=0: sys.exit(f"rejected prefix {k} at minor {i+1}")
        for j in range(i+1,q):
            for t in range(j,q):
                num = pivot*M[j][t]-M[i][j]*M[i][t]
                M[j][t],rem = divmod(num,prev)
                if rem: sys.exit("nonintegral exact division")
        prev = pivot
total = sum(row["b"] for row in proof["cuts"])
den = sum(weights)
print(f"verified {len(proof['cuts'])} prefix bounds, weighted aggregate >= {total}, robust optimum >= {-(-total//den)}")
