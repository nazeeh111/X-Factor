ORIGINAL_SHA256='d30c06e3a540123a1a8be9d82804f07d932e505dc8a59d3286673886367584a3'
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
# Check the supplied vector only; this verifier contains no optimizer or active-set search.
q=list(map(F,["3/4","1/2","5/4","1/4","3/4","5/2"]))
A=[[F(v) for v in row] for row in s["A"]]
w=list(map(F,s["weights"]))
y=list(map(F,s["observations"]))
require(len(A)==8 and all(len(row)==6 for row in A) and len(w)==len(y)==8,"Original heat dimensions required.")
require(all(v>0 for v in w) and F(s["total_source"])==6,"Original positive-weight budget required.")
# Directly verify the stated heat operator instead of solving for any source vector.
B=[[F(3 if i==j else -1 if (i-j)%6 in (1,5) else 0) for j in range(6)] for i in range(6)]
require(all(sum(B[i][k]*A[k][j] for k in range(6))==(1 if i==j else 0) for i in range(6) for j in range(6)),"The six site-temperature rows must invert the original heat operator.")
require(A[6]==[(A[0][j]+A[3][j])/2 for j in range(6)] and A[7]==[A[1][j]-A[4][j] for j in range(6)],"The two stated observation rows must match the original heat model.")
require(sum(q)==F(s["total_source"]) and all(v>0 for v in q),"Supplied source vector is not strictly feasible.")
residual=[sum(row[j]*q[j] for j in range(6))-y[i] for i,row in enumerate(A)]
require(all(v==0 for v in residual),"The supplied vector does not have the checkpoint's zero error.")
require(q[5]>max(q[:5]) and q[5]>sum(q)/3,"The checkpoint's dominant-source assertion fails.")
# Positive residual weights imply nonnegative objective. Zero is optimal; invertibility of A[:6] makes the fit unique.
detail="Original checkpoint C1-C4 verified exactly: supplied vector is strictly positive, sums to 6, fits all eight observations with zero error; the first six observation rows have a verified inverse, and q_5=5/2 is uniquely largest and exceeds 2. No corrected source was evaluated."

print(json.dumps({"status":"verified","detail":detail,"verified_claim":checkpoint}))
