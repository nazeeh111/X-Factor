## Q1

The minimum additional cost is **10**. The complete list of minimizing chord sets is

| Added chords | Cost |
|---|---:|
| 02, 13, 24, 25 | 2 + 5 + 2 + 1 |
| 02, 24, 15, 03, 14 | 2 + 2 + 4 + 1 + 1 |
| 02, 24, 15, 03, 25 | 2 + 2 + 4 + 1 + 1 |

Let (G) be the installed graph, with all six vertices retained even when some are isolated. The exact criterion is that **after deleting any set of at most two installed edges, every connected component contains an odd cycle**. This includes isolated vertices as components that fail the criterion. In this problem there are always at least six installed edges, so checking exactly two deletions also suffices. A nonzero null vector for a smaller deletion would persist under further deletion.

To prove the criterion, write (M) for the linear map with ((Mx)_{ij}=x_i+x_j). Two true report vectors can lead to the same observed vector precisely when they differ in at most two coordinates. Necessity follows by assigning each differing coordinate to one of two single-error budgets and constructing an observed vector from the two reports. Sufficiency follows because an observation within one change of each report would force the reports to differ in at most two coordinates. Thus uniqueness for distinct offsets requires that every nonzero (x) give at least three nonzero entries of (Mx). Equivalently, the rows remaining after any deletion of up to two edges must have trivial kernel.

The kernel equations on a surviving edge are (x_j=-x_i). An odd cycle forces its vertices to be zero, and the equations propagate zero through their connected component. A bipartite component allows a nonzero solution, with a constant on one part and its negative on the other, and zero elsewhere. This proves both directions.

For an exhaustive certificate, the following Python checks all (2^9) chord sets using only integer arithmetic. Checking ternary vectors suffices: if a real vector has at most two nonzero report entries, delete those edges and choose a surviving bipartite component. Its (+1,-1) coloring, extended by zero, gives a nonzero ternary vector with report support within the same deleted edges.

```python
from itertools import product

cycle = [(0,1),(1,2),(2,3),(3,4),(4,5),(5,0)]
chords = [(0,2),(1,3),(2,4),(3,5),(0,4),(1,5),(0,3),(1,4),(2,5)]
prices = [2,5,2,5,4,4,1,1,1]
patterns = []
for x in product((-1,0,1), repeat=6):
    if any(x):
        base = sum(x[i]+x[j] != 0 for i,j in cycle)
        if base < 3:
            mask = sum(1 << n for n,(i,j) in enumerate(chords)
                       if x[i]+x[j] != 0)
            patterns.append((base, mask))

feasible = []
for mask in range(1 << len(chords)):
    if all(base + (mask & flags).bit_count() >= 3
           for base,flags in patterns):
        selected = [i for i in range(len(chords)) if (mask >> i) & 1]
        feasible.append((sum(prices[i] for i in selected),
                         tuple(chords[i] for i in selected)))
minimum = min(cost for cost, _ in feasible)
print(minimum, [edges for cost, edges in feasible if cost == minimum])
```

The output has minimum 10 and exactly the three sets in the table. An independent enumeration by two-edge deletion and component coloring gives the same result.

## Q2

Let (L=ln 2). The complete family after the five first-sensor readings is
[
b=rac1{10},qquad
rac{6L}{35}le klerac{8L}{5},qquad
C=rac{25k^2}{6L^2},qquad
g_1=rac{8L}5-k,qquad
g_2=rac{7L}5,C-k.
]
The optimal second-sensor time is **(t=1)** in the given time units, independent of (k). The second-sensor reading (3/25) gives
[
(b,C,k,g_1,g_2)
=left(rac1{10},rac{25}{24},rac L2,rac{11L}{10},rac{23L}{24}ight).
]

To see why the finite data identify the family, scale the state to (u=(T_1,sqrt C,T_2)^mathsf T). Then (u'=-Su) with (u(0)=(1,0)^mathsf T) and
[
S=egin{pmatrix}a&-q\-q&dend{pmatrix},qquad
a=k+g_1,quad d=(k+g_2)/C,quad q=k/sqrt C>0.
]
The trace is positive and (det S=[k(g_1+g_2)+g_1g_2]/Cge0). The real eigenvalues are distinct because (q>0), so write them as (0lelambda_1<lambda_2). Neither eigenvector can have first coordinate zero, so (T_1(t)=w_1e^{-lambda_1t}+w_2e^{-lambda_2t}) with positive weights summing to one. In fact the weights are squared first coordinates of the normalized eigenvectors.

Write (r_i=e^{-lambda_i}). The differences (D_n=Y(n)-Y(n+1)) remove (b) and are
[
(D_0,D_1,D_2,D_3)=(13/20,17/80,5/64,41/1280).
]
They satisfy (D_{n+2}=sD_{n+1}-pD_n), where (s=r_1+r_2) and (p=r_1r_2). The equations at (n=0,1) have determinant (D_0D_2-D_1^2=9/1600), so they fix (s=3/4) and (p=1/8) uniquely. The roots are (1/2) and (1/4), yielding (lambda_1=L) and (lambda_2=2L). The determinant also rules out a single surviving mode in the differences, including the case where one eigenvalue is zero. From (w_1+w_2=1) and (D_0=w_1/2+3w_2/4), the weights are (2/5,3/5). The initial reading, with (T_1(0)=1), gives (b=1/10).

Now (a=-T_1'(0)=8L/5), and (d=3L-a=7L/5). The determinant (2L^2) gives (q^2=ad-2L^2=6L^2/25). Thus the data fix (a,d,q). Conversely, any (k) in the interval shown gives these same entries of (S), the same scaled initial state, and hence the same (T_1) and all five readings. The upper bound comes from (g_1ge0), and the lower bound comes from (g_2=d k^2/q^2-kge0) with (k>0). Both endpoints are feasible.

The off-diagonal entry of (e^{-St}) is (q(e^{-Lt}-e^{-2Lt})/L), obtained by using the two spectral projectors ((2LI-S)/L) and ((S-LI)/L). Dividing by (sqrt C=k/q) gives
[
T_2(t)=rac{q^2}{Lk}igl(e^{-Lt}-e^{-2Lt}igr).
]
Along the family, the absolute derivative with respect to (k) is (q^2(e^{-Lt}-e^{-2Lt})/(Lk^2)), with the same formula for one-sided sensitivity at an endpoint. For (t>0), (z=e^{-Lt}) ranges over ((0,1)). The time-dependent factor is (z(1-z)), uniquely maximized at (z=1/2) and thus (t=1). At that time (T_2(1)=3L/(50k)), which is strictly decreasing in (k) on the feasible interval. Setting it equal to (3/25) gives (k=L/2) and the remaining values follow from the family.

## Q3

The maximum guaranteed reward with revelation at slot 4 is **39**. With a fixed schedule it is **35**. When the scenario is known before slot 1, the optimum is **42 in each scenario**.

Each character below is one slot, and a period denotes idle. The balances are measured after that slot’s action, with harvest credited and capped before paying its energy.

| Information and scenario | Schedule | End-of-slot balances | Reward |
|---|---|---|---:|
| Reveal at 4, H | `AADB.EE.` | 3, 3, 2, 0, 2, 1, 0, 3 | 39 |
| Reveal at 4, J | `AADEEB..` | 3, 3, 2, 1, 0, 0, 1, 2 | 39 |
| Fixed, H | `DB.AACCC` | 4, 3, 3, 1, 1, 2, 3, 3 | 35 |
| Fixed, J | `DB.AACCC` | 4, 3, 3, 3, 3, 3, 2, 1 | 35 |
| Known before slot 1, H | `CCCD.EEB` | 3, 3, 1, 0, 2, 1, 0, 1 | 42 |
| Known before slot 1, J | `B.EEDCCC` | 3, 5, 1, 0, 2, 2, 1, 0 | 42 |

The adaptive policy runs A in slots 1–2 and D in slot 3 in both scenarios. At revelation it takes the appropriate continuation from the first two rows. Both continuations complete A, B, D and E.

For an exact upper bound, generate every schedule obeying time, duration, deadline and one-use constraints by appending either a single idle slot or a complete block for one unused job. This enumerates all structurally allowed schedules, since every such schedule can be read left to right as these blocks. Simulate each for each scenario. For a three-slot prefix (p), let (V_H(p),V_J(p)) be the best reward among feasible complete schedules with that prefix in each scenario, omitting prefixes that cannot be completed there. Every deterministic policy must have a single common prefix because its information is identical in slots 1–3. For a common prefix, the two completions can be independently selected from their respective feasible sets, giving an exact value of (min(V_H(p),V_J(p))).

A job started before slot 4 has a uniquely determined remaining length if any of it straddles slot 4. The common prefix records its label and start slot. Because the generator appends whole, fixed-length blocks and permits each job only once, every completion of that prefix executes its remaining slots. If it cannot be completed because of one scenario’s energy constraints, that prefix has no feasible completion there and is excluded. This also handles the case of several pre-revelation slots of the same job, since the label and the beginning of the run are visible in the prefix. The fixed schedule case tests the entire sequence against both scenarios, and the known-scenario case maximizes over each scenario’s feasible set separately.

The following certificate generates 3,494 structurally allowed sequences. Of those, 1,025 are feasible in both scenarios. The maximum over common prefixes is 39, the maximum over their common feasible schedules when a whole sequence is fixed is 35, and the individual maxima are 42 and 42.

```python
jobs = dict(A=(2,2,5,6), B=(1,2,8,7), C=(3,2,8,9),
            D=(1,1,6,13), E=(2,4,7,13), F=(1,4,7,3))
H = (2,2,0,0,2,3,3,3)
J = (2,2,0,3,3,2,1,1)

def schedules(s="", used=frozenset(), reward=0):
    if len(s) == 8:
        yield s, reward
        return
    yield from schedules(s+".", used, reward)
    for job,(duration,energy,deadline,value) in jobs.items():
        if job not in used and len(s)+duration <= deadline:
            yield from schedules(s+job*duration, used|{job}, reward+value)

def feasible(s, harvest):
    battery = 5
    for job,h in zip(s,harvest):
        energy = 0 if job == "." else jobs[job][1]
        battery = min(5,battery+h)-energy
        if battery < 0:
            return False
    return True

best_h, best_j = {}, {}
fixed = []
count = 0
for s,reward in schedules():
    count += 1
    h, j = feasible(s,H), feasible(s,J)
    p = s[:3]
    if h:
        best_h[p] = max(best_h.get(p, -1), reward)
    if j:
        best_j[p] = max(best_j.get(p, -1), reward)
    if h and j:
        fixed.append(reward)

adaptive = max(min(best_h[p], best_j[p])
               for p in best_h.keys() & best_j.keys())
print(count, len(fixed), adaptive, max(fixed),
      max(best_h.values()), max(best_j.values()))
# 3494 1025 39 35 42 42
```
