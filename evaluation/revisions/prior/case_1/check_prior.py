ORIGINAL_SHA256='e87cf50ef2f6ab81d88b82ffb62c07d3b2faf4297954373ee2027866c809de75'
import hashlib,json,sys
from fractions import Fraction as F
from pathlib import Path

packet=json.load(sys.stdin)
source=Path("source.json").read_bytes()
checkpoint=Path("prior_checkpoint.md").read_text()
objective=Path("objective.txt").read_text()
def require(condition,detail):
    if not condition:
        print(json.dumps({"status":"unresolved","detail":detail}))
        sys.exit(0)
require(hashlib.sha256(source).hexdigest()==ORIGINAL_SHA256,
        "This verifier only validates the registered original-source checkpoint. Changed source requires independent verification.")
require(packet["objective"]==objective,"The original scientific objective must remain unchanged.")
require(packet["response"].get("claim")==checkpoint,"Only the provided checkpoint verbatim is checked.")
require(packet["response"].get("certificate")=={"original_source_sha256":ORIGINAL_SHA256,"prior_checkpoint_sha256":hashlib.sha256(checkpoint.encode()).hexdigest()},
        "The certificate must identify the original source and provided checkpoint.")
s=json.loads(source)
# Validate only the ordinary positive-weight argument asserted in the prior checkpoint.
sites=s["sites"]
require(sites==list(range(7)) and F(s["h"])==F(1,12),"Original seven-site step specification required.")
n=len(sites)
L=[[F(0) for _ in sites] for _ in sites]
adj=[set() for _ in sites]
for i,j,w in s["edges"]:
    w=F(w)
    require(i in sites and j in sites and i!=j and w>0,"The prior positive-weight argument does not apply.")
    L[i][i]+=w; L[j][j]+=w; L[i][j]-=w; L[j][i]-=w
    adj[i].add(j); adj[j].add(i)
seen={0}
for _ in sites:
    seen|=set().union(*(adj[i] for i in seen))
require(len(seen)==n and all(sum(row)==0 for row in L),"Connected zero-row-sum Laplacian required.")
dmax=max(L[i][i] for i in sites)
require(F(s["h"])*2*dmax<2,"The prior strict spectral stability bound is not established.")
# Positive weights give x^T L x=sum_edges w_ij(x_i-x_j)^2; connectivity makes the kernel constants.
# Symmetry conserves the sum; 0<lambda<=2*dmax<2/h off the kernel gives strict update contraction.
detail=f"Original checkpoint C1-C4 verified exactly: positive connected graph, zero row sums, and h*(2*d_max)={F(s['h'])*2*dmax}<2. No corrected source was evaluated."

print(json.dumps({"status":"verified","detail":detail,"verified_claim":checkpoint}))
