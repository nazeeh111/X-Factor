"""Independent single-paper exact check. Read only case.json and observations.json."""
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
from typing import NamedTuple
import hashlib
import json

if not __debug__:
    raise SystemExit("Run without optimization. The checker uses assertions.")


def dot(a, b):
    assert len(a) == len(b)
    return sum((x*y for x, y in zip(a, b) if x and y), F(0))


def apply(matrix, column):
    return [dot(row, column) for row in matrix]


def minor(M, i, j):
    return [row[:j] + row[j+1:] for k, row in enumerate(M) if k != i]


def determinant(M):
    # Exact Laplace expansion. In this problem each connected block has size <= 5.
    if len(M) == 0:
        return F(1)
    return sum(((-1)**j * a * determinant(minor(M, 0, j))
                for j, a in enumerate(M[0]) if a), F(0))


def precision(V):
    n = len(V)
    assert all(len(row) == n for row in V)
    assert V == list(map(list, zip(*V)))
    P = [[F(0) for _ in range(n)] for _ in range(n)]
    unused = set(range(n))
    while unused:
        block = {min(unused)}
        while True:
            linked = {j for i in block for j, v in enumerate(V[i]) if v}
            if linked <= block:
                break
            block |= linked
        assert block <= unused and len(block) <= 5
        unused -= block
        ids = sorted(block)
        M = [[V[i][j] for j in ids] for i in ids]
        # Sylvester's criterion block by block, followed by the adjugate formula.
        for k in range(1, len(M)+1):
            det = determinant([row[:k] for row in M[:k]])
            assert det > 0
        for j, c in enumerate(ids):
            for i, r in enumerate(ids):
                val = (-1)**(i+j) * determinant(minor(M, j, i)) / det
                assert isinstance(val, F)
                P[r][c] = val
    for i, row in enumerate(P):
        assert apply(V, row) == [int(i == j) for j in range(n)]
    return P


class Fit(NamedTuple):
    q: F
    m: F
    prec: F

    def at(self, m):
        return self.q + self.prec*(m-self.m)**2


def fit(z, V):
    # Recover the maximizing contrast and check it in the original metric.
    P = precision(V)
    a = apply(P, [1]*len(z))
    v = apply(P, z)
    assert sum(a) > 0
    m = sum(v) / sum(a)
    w = [vi-m*ai for vi, ai in zip(v, a)]
    assert sum(w) == 0
    d = apply(V, w)
    assert d == [zi-m for zi in z]
    q = dot(z, w)
    assert q == dot(w, d) > 0
    return Fit(q, m, sum(a))


def probability2(q, base, nu=15):
    # Integrate the chi-square(4) survival against the independent denominator.
    # If x = (q-base)/base then E[(1+xW/2)exp(-xW/2)], W ~ chi-square(nu).
    assert q >= base > 0
    x = (q-base) / base
    return (2+(nu+2)*x)**2 / (4*(1+x)**(nu+2))


def floor_string(x, places=28, root=False):
    assert x >= 0
    den = 10**places
    if root:
        k = isqrt(x*den*den // 1)
        assert k*k <= x*den*den < (k+1)**2
    else:
        k = x*den // 1
        assert k <= x*den < k+1
    return f"{k//den}.{k%den:0{places}d}"


def in_cell(x, left, root=False):
    a = F(left)
    delta = F(1, 10**len(left.split('.')[1]))
    b = a+delta
    assert a >= 0
    if root:
        a, b = a*a, b*b
    assert a <= x < b, (left, floor_string(x, 30, root))


def near(x, value, root=False):
    mid = F(value)
    half = F(1, 2*10**len(value.split('.')[1]))
    a, b = mid-half, mid+half
    assert a > 0
    if root:
        a, b = a*a, b*b
    assert a <= x <= b, (value, floor_string(x, 30, root))


raw = Path("observations.json").read_bytes()
assert hashlib.sha256(raw).hexdigest() == "bb4a9608904146a2c553e6bbcc6672e58855489022fe8a580b6f6be03de2c337"
data = json.loads(raw, parse_float=F)
case = json.loads(Path("case.json").read_text(encoding="utf-8"))
code = case["code"]
label = case["label"]

# Assemble a 20x20 correlation matrix and scale once by the full s.d. vector.
z = [F(v) for v, _ in data["archive"]["obs"]] + list(map(F, data["current_estimates"]))
sig = [F(v) for _, v in data["archive"]["obs"]]
sig.extend([v*n / 10**7 for v, n in zip(z[16:], data["relative_uncertainty_tenths_ppm"])])
j = data["apparatus_id"] - 1
assert len(z) == len(sig) == 20 and j == 1 and sig[4:6] == [77, 78]
s = sig[j]
X = z[j]
x, y = z[:16], z[16:]
M = max(y)
assert s == 160 and X == 6675540 and M == 6674021
assert sig[16:] == list(map(F, ["154.8284944", "202.2228363", "250.2238875", "626.6544204"]))
corr = [[F(i == k) for k in range(20)] for i in range(20)]
for a, h, v in data["archive"]["links"]:
    corr[a-1][h-1] = corr[h-1][a-1] = v
for i, row in enumerate(data["correlation_hundredths"], 16):
    corr[i][16:] = [F(c, 100) for c in row]
assert all(sum(map(abs, row)) < 2 and row[k] == 1 for k, row in enumerate(corr))
assert sum(map(abs, corr[j])) == 1
base = [[r*sig[i]*sig[k] for k, r in enumerate(row)] for i, row in enumerate(corr)]
S = [row[:16] for row in base[:16]]
T = [row[16:] for row in base[16:]]
Tinv = precision(T)
archive = fit(x, S)
rest = fit(x[:j]+x[j+1:], minor(S, j, j))
new = fit(y, T)
QA = archive.q
goal = F(1, 400)


def fvalue(q):
    return 15*(q-QA)/(4*QA)


def p2(q):
    return probability2(q, QA)


def evaluate(b):
    assert len(b) == 4
    V = [row[:] for row in base]
    for i, bi in enumerate(b, 16):
        V[j][i] = V[i][j] = F(bi)
    r2 = dot(b, apply(Tinv, b)) / s**2
    assert 0 <= r2 < 1
    out = fit(z, V)
    # Verify the alternate conditional score as an identity in the trial mean.
    for m in [out.m-1, out.m, out.m+1]:
        d = [v-m for v in y]
        a = (X-m)/s
        g = dot(b, apply(Tinv, d))/s
        assert rest.at(m)+new.at(m)+(a-g)**2/(1-r2) == out.at(m)
    return r2, out


def slack(m, r, q):
    # The squared slack is meaningful only after confirming h > 0.
    A, C, a = rest.at(m), new.at(m), abs(X-m)/s
    h = (q-A)*(1-r*r) - a*a - C
    return h, h*h-4*r*r*a*a*C


def bound(m, r, k, kind):
    O, C, a = rest.at(m), new.at(m), abs(X-m)/s
    assert 0 < r < 1 and 0 < C and 0 < k
    assert O+a*a == archive.at(m)
    d = [v-m for v in y]
    assert dot(d, apply(Tinv, d)) == C
    if kind == "score":
        q = k
    else:
        assert C < k*k
        if kind == "old":
            q = O+C+(a+r*k)**2/(1-r*r)
        elif kind == "new":
            q = O+a*a+(k+r*a)**2/(1-r*r)
        elif kind == "cross":
            q = O+(a*a+C+2*r*a*k)/(1-r*r)
        else:
            raise ValueError(kind)
    h, margin = slack(m, r, q)
    assert h > 0 and margin > 0
    assert p2(q) > goal
    return q


def q_bracket(lo, hi):
    assert QA < lo < hi
    assert p2(lo) > goal > p2(hi)


def critical_f(lo, hi):
    q_bracket(QA*(1+4*F(lo)/15), QA*(1+4*F(hi)/15))


# Checks of shared model assumptions, optional controls and derivative signs.
zero = evaluate([0]*4)[1]
assert zero.q == QA + new.q + archive.prec*new.prec*(archive.m-new.m)**2/(archive.prec+new.prec)
drop = fit(z[:j] + z[j+1:], minor(base, j, j))
omit2 = probability2(drop.q, rest.q, 14)
in_cell(archive.m, "6674300.395607")
in_cell(QA, "195.67875422296887544")
in_cell(zero.q, "242.85029116011258")
in_cell(fvalue(zero.q), "0.90399831201258")
in_cell(p2(zero.q), "0.48630559776943", True)
in_cell(omit2, "0.38228648947051", True)
assert new.q > 25 and new.m < M < rest.m < archive.m < X
slope = new.prec*(X-new.m)
assert (s*slope)**2-new.at(X) > 26
assert (s*slope)**2 > F("1.061")**2*new.at(X)
assert archive.prec*(archive.m-M) > F(".19") and new.at(M) < 36
assert X-M < 10*s and 0 < (s*new.prec*(M-new.m))**2 < F(".6")**2*new.at(M)
assert 12*F(".6")/s/(1-F(".6")**2) < F(".071") < F(".19")

L, U, m, K = (F(case[name]) for name in ("L", "U", "m", "K"))
b = list(map(F, case["b"]))
assert 0 < L < U < 1 and M < m < X
assert U-L == F(1, 10**len(case["L"].split('.')[1])) < F("0.0001")
cap = bound(m, L, K, case["kind"])
r2, witness = evaluate(b)
q, D = witness.q, witness.q-QA
pw = p2(q)
assert L*L < r2 < U*U < 1 and M < witness.m < X
assert p2(cap) > goal > pw
assert 0 < L*L < U*U and L*L > F(".25725") and U*U < F(".25735")
assert all(0 < v < s*sd for v, sd in zip(b, sig[16:]))
for bi, sd, val in zip(b, sig[16:], [".3000045", ".0902383", ".4844871", ".0748350"]):
    near(bi/(s*sd), val)

# The integer witness is scored only where submitted. These secondary checks
# also test sensitivity to reversing all signs or one covariance unit.
if code != 5:
    integer = [7432, 2920, 19397, 7503]
    ri, basic = evaluate(integer)
    assert L**2 < ri < F(".507219")**2 and p2(basic.q) < F(".049999")**2
    assert basic.q-QA > F("159.44445")
    in_cell(ri, "0.50721810951713095", True)
    in_cell(basic.q, "355.12321170877790572")
    in_cell(fvalue(basic.q), "3.05560364969658051")
    in_cell(p2(basic.q), "0.04999829678952976", True)
if code in [2, 4, 6, 13, 18]:
    rn, neg = evaluate([-v for v in b])
    assert rn == r2 and F(".9266075")**2 < p2(neg.q) < F(".9266076")**2
if code in [3, 9]:
    rm, miss = evaluate([7432, 2920, 19396, 7503])
    assert rm < L*L and p2(miss.q) > goal
    near(p2(miss.q), ".05000746", True)

# Exact checks of paper-specific lower ceilings, upper signs and side claims.
if code == 1:
    assert b == [F("11.905434290972")*(m-v) for v in y]
    assert (X-m)/s == F("7.9609837875")
    in_cell(cap-QA, "159.44261164572703")
    in_cell(fvalue(cap), "3.05556827590071")
    in_cell(p2(cap), "0.0500000000002832", True)
    in_cell(r2, "0.5072140016618799", True)
    in_cell(D, "159.44261164612242")
    in_cell(fvalue(q), "3.05556827590829")
    in_cell(pw, "0.0499999999999183", True)
elif code == 2:
    h, margin = slack(m, L, K)
    assert h > 55 and margin > F("1.7e-14") and p2(K)-goal > F("1.09e-20")
    assert U*U-r2 > F("1.34e-19") and goal-pw > F("5.5e-21")
    in_cell(r2, "0.50721400166168308186698", True)
    in_cell(q, "355.12136586900282437914723")
    in_cell(fvalue(q), "3.05556827590659477626023")
    assert min(slack(m, U, K+F("1e-15"))) > 0
    eps = F(".000002")
    assert archive.prec*eps**2 > F("1e-15") and M < m-eps < m+eps < X
    h2, margin2 = slack(F(6674266), F(".50721"), F("355.121"))
    assert h2 > 55 and margin2 > F(".113") and p2(F("355.121")) > F(".05000033")**2
elif code == 3:
    assert (X-m)/s == F("7.96098378690656875")
    assert p2(cap) > F(".0500000000000012")**2 and pw < F(".0499999999999990")**2
    qlo, qhi = F("355.12136586900282"), F("355.12136586900283")
    q_bracket(qlo, qhi)
    assert cap < qlo < qhi < q
    assert F("3.05556827590659") < fvalue(qlo) < fvalue(qhi) < F("3.05556827590660")
    lower = rest.at(M)+new.at(M)+((X-M)/s+5*L)**2/(1-L**2)
    upper = rest.at(m)+new.at(m)+((X-m)/s+U*K)**2/(1-U**2)
    assert new.at(M) > 25 and lower > 388 and upper < 356 and rest.at(X) > 1265
    # Free loading h in the claimed latent-factor construction is admissible
    # whenever h**2 > r**2. Verify one interior point by principal minors.
    h = F(3, 4)
    assert r2 < h*h < 1
    noise = [[T[i][k]-b[i]*b[k]/(s*h)**2 for k in range(4)] for i in range(4)]
    precision(noise)
elif code == 4:
    critical_f("3.05556827590659477", "3.05556827590659478")
    in_cell(cap, "355.12136586869588496")
    in_cell(fvalue(cap), "3.05556827590071256")
    in_cell(p2(cap), "0.05000000000028322", True)
    assert F(".5072140016618348802")**2 < r2 < F(".5072140016618348803")**2
    in_cell(q, "355.12136586907103423")
    in_cell(fvalue(q), "3.05556827590790195")
    in_cell(pw, "0.04999999999993705", True)
    assert p2(cap) > F(".05000000000028")**2 and pw < F(".04999999999994")**2
elif code == 5:
    assert (X-m)/s == F("7.960983786875")
    assert (K-F("1e-24"))**2 <= new.at(m) < K*K
    loose = bound(m, L, K, "old")
    assert cap < loose < F("355.121365868247")
    assert p2(loose) > F(".05000000000069")**2 and pw < F(".04999999999813")**2
    assert F(".507214001666215038")**2 < r2 < F(".507214001666215039")**2
    assert F("355.121365871039") < q < F("355.121365871040")
    q_bracket(F("355.1213658690028"), F("355.1213658690029"))
    b4 = list(map(F, ["7431.8792", "2919.7196", "19396.8406", "7503.3118"]))
    _, round4 = evaluate(b4)
    assert p2(round4.q) > goal
    near(p2(round4.q), ".050000000370246", True)
elif code == 6:
    q_bracket(QA+F("159.44261164603394"), QA+F("159.44261164603395"))
    critical_f("3.05556827590659", "3.05556827590660")
    assert (X-m)/s == F("7.9609837875")
    assert cap-QA < F("159.442611645277665") and p2(cap) > F(".05000000000069785")**2
    in_cell(r2, "0.507214001664989040", True)
    assert F("159.442611647519465") < D < F("159.442611647519466")
    assert F("3.055568275935063") < fvalue(q) < F("3.055568275935064")
    assert F(".04999999999862924")**2 < pw < F(".04999999999862925")**2
elif code == 8:
    assert (X-m)/s == F("7.960983786875")
    qminus, qplus = F("355.1213658689"), F("355.12136586904")
    assert qminus - F("2e-10") == K
    assert p2(qminus) - goal > F("9e-15") and goal - p2(qplus) > F("3e-15")
    assert q > qplus+F("3.8e-11") and basic.q > qplus+F("3.8e-11")
    assert min(slack(m, L, F("355.12136586869"))) <= 0
    # Review control. Squaring the wrong sign would accept a false cap.
    wrong_h, wrong_margin = slack(m, L, F(200))
    assert QA < 200 and wrong_h < 0 < wrong_margin
    in_cell(r2, "0.50721400166185101", True)
    in_cell(q, "355.12136586907828338")
    in_cell(fvalue(q), "3.05556827590804087")
    in_cell(pw, "0.04999999999993037", True)
    assert rest.at(X) > 1265 > qplus and U**2*s**2*new.prec < 1
    assert rest.prec*(M-rest.m) + new.prec*(M-new.m) < F("-.11")
elif code == 9:
    assert (X-m)/s == F("7.96098378690625")
    dlow, dhigh = F("159.442611646033948877"), F("159.442611646033948878")
    q_bracket(QA+dlow, QA+dhigh)
    assert cap-QA < F("159.442611646033948876") < dlow < dhigh < D
    short = bound(F("6674266.24"), F(".507214"), F("6.816558734"), "new")
    assert short-QA < F("159.442611")
    in_cell(r2, "0.5072140016616830817354899", True)
    in_cell(q, "355.1213658690028243200610068")
    in_cell(D, "159.4426116460339488784067321")
    in_cell(fvalue(q), "3.0555682759065947751278987")
    in_cell(pw, "0.0499999999999999999988999", True)
    # Review controls at much less than binary64 resolution.
    shrunk2, shrunk = evaluate([v*(1-F("8e-21")) for v in b])
    raised2, raised = evaluate([v*(1+F("12e-21")) for v in b])
    assert L*L < shrunk2 < U*U and p2(shrunk.q) > goal
    assert U*U < raised2 < 1 and p2(raised.q) < goal
    assert (K-F("1e-20"))**2 < new.at(m)
    weak = archive.at(m) + (K+F("1e-17")+L*abs(X-m)/s)**2/(1-L**2)
    assert p2(weak) < goal
    rn, neg = evaluate([-v for v in integer])
    assert rn == ri and F(".92660")**2 < p2(neg.q) < F(".92661")**2
    for bi, sd, val in zip(integer, sig[16:], [".30001", ".09025", ".48449", ".07483"]):
        near(F(bi)/(s*sd), val)
elif code == 13:
    q_bracket(QA+F("159.442611646033"), QA+F("159.442611646034"))
    assert cap-QA < F("159.442611645736")
    assert p2(bound(m, F(1, 2), K, "new")) > F(".053")**2
    in_cell(r2, "0.507214001661786593", True)
    assert F("159.442611646080") < D < F("159.442611646081")
    in_cell(pw, "0.049999999999957080", True)
elif code == 18:
    assert (X-m)/s == F("7.96098378690656875")
    in_cell(rest.at(m), "133.11390872947795502773")
    in_cell(new.at(m), "46.46564264983176737433")
    in_cell(cap, "355.12136586900280088948")
    in_cell(p2(cap), "0.05000000000000002161", True)
    small = bound(m, F(".50721"), K, "old")
    in_cell(small, "355.11956775685587329343")
    in_cell(p2(small), "0.05000165923269890448", True)
    assert p2(small) > F(".05000165")**2
    in_cell(r2, "0.50721400166168390000", True)
    in_cell(q, "355.12136586900319200673")
    in_cell(fvalue(q), "3.05556827590660182149")
    in_cell(pw, "0.04999999999999966071", True)
    in_cell(p2(neg.q), "0.92660755986992", True)
    in_cell(rest.m, "6674226.74")
    in_cell(slope, "0.09628635")
    in_cell(new.at(X)/(s*s), "0.09073670", True)
    # Deliberately weakened constants mentioned in the packet.
    assert F("6.816571179840475")**2 < new.at(m)
    shrunk2, shrunk = evaluate([v*F(".9999999999999983") for v in b])
    assert L*L < shrunk2 < U*U and p2(shrunk.q) > goal
else:
    raise ValueError(code)

# Strictly positive lower margins after rounding down. A zero would require
# a finer display here. No decimal truncation enters the proof above.
margins = [p2(cap)-goal, goal-pw, U*U-r2]
assert min(margins) > F("1e-30")
print(label, "PASS", case["L"], case["U"], "case", code)
print("  cap Q", floor_string(cap), "p", floor_string(p2(cap), root=True))
print("  witness r", floor_string(r2, root=True), "Q", floor_string(q))
print("  witness F", floor_string(fvalue(q)), "p", floor_string(pw, root=True))
print("  margins", *(floor_string(d, 30) for d in margins))
if code == 8:
    print("  false cap control |h|", floor_string(-wrong_h), "positive squared slack", floor_string(wrong_margin))
if code == 9:
    print("  shrunk r", floor_string(shrunk2, root=True), "p", floor_string(p2(shrunk.q), root=True))
    print("  raised r", floor_string(raised2, root=True), "p", floor_string(p2(raised.q), root=True))
    print("  weakened cap p", floor_string(p2(weak), root=True))
