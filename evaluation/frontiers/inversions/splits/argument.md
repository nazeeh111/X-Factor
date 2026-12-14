# How the inversion certificate works

## Scope

The certificate concerns the 450 records in `input.txt`, whose SHA-256 digest is
`43d24cd53512be6b0c575b98a655fa2a7410b80474bcd308b56e5e412208cd36`.
The third column fixes the reference order on each machine. Operations run
without interruption, all releases are at least zero, and waiting is allowed.
A feasible order admits integer earliest start times, since its job and
machine precedences form an acyclic graph with integer operation lengths.
Consequently a strict improvement on 1783 would fit the horizon 1782.

Write \(k_a\) for the number of reversed pairs on machine \(a\), and
\(K=\sum_a k_a\). The question supplies a premise for this improvement horizon.
At least 14, 8, 3 and 1 machines respectively have maximum reversed rank
difference at least 1, 2, 3 and 4. A reversed pair at distance \(d\) requires
at least \(d\) inversions. Each of the \(d-1\) intervening ranks is either
before the originally earlier endpoint or after the originally later
endpoint in the new order, so accounts for another distinct reversed pair.
It follows that the number of machines with \(k_a\ge h\) is at least
\(q_h\), where \((q_1,q_2,q_3,q_4)=(14,8,3,1)\) and larger levels have
zero required count. The earlier exclusions at 26 and 27 are unnecessary.
For a proposed total upper bound \(B\), each coordinate satisfies
\(k_a\le B-22\). Removing one machine leaves the other machines responsible
for at least \(13+7+2+0=22\) units across the first four levels.

## Interval and budget tests

A node contains one interval \([l_a,u_a]\) per machine for the unknown
inversion count and a release date and completion deadline per operation.
Initially all cost intervals are \([0,B-22]\) and the time windows are
\([0,1782]\). For each level \(h\), let \(m_h\) count the lower endpoints
at least \(h\), and \(c_h\) count the upper endpoints at least \(h\).
Reject a node if any \(c_h<q_h\) or if

\[
  \sum_{h\ge1}\max(m_h,q_h)>B.
\]

Indeed, a total inversion count equals the sum of the counts of machines
at each positive level. Where \(c_h=q_h\), every machine still capable of
that level must attain it. To test raising a lower endpoint, increase
the displayed sum by one at each newly reached level where
\(m_h\ge q_h\). Once this would exceed the budget, all larger candidate
values may also be discarded. Each such deduction uses only necessary
conditions, so doing some of them with earlier, wider intervals is harmless.

## Exact calculation on one machine

Index its 30 operations by incumbent rank. At a prefix of a candidate order
let \(S\) be the placed ranks, \(c\) the number of inversions already charged.
Appending \(j\notin S\) charges the number of unplaced ranks less than \(j\).
Each reversed pair is charged on its first appearance. Starting from
\((\varnothing,0)\), generate every such transition with new cost at most
\(u_a\). This finite directed acyclic graph includes every permitted
permutation. Its terminal states are accepted only for costs at least
\(l_a\).

Write \(r_j,d_j,p_j\) for release, deadline and duration. A forward pass
starts at zero. On edge \(v\xrightarrow{j}w\), the earliest finish is
\(F=\max(E_v,r_j)+p_j\). If \(F\le d_j\), minimize \(E_w\) with this value.
Earlier completion can wait, so retaining the minimum is exact. The lowest
reachable accepted terminal cost gives a valid new lower endpoint.
An empty terminal set proves a contradiction.

At accepted terminals initialize the latest prefix completion to 1782.
On a backward pass through reachable states, set \(D=\min(L_w,d_j)\).
An edge supports a full schedule precisely when \(F\le D\), treating
unreachable suffixes as having latest time \(-1\). For each supported edge,
maximize \(L_v\) with \(D-p_j\). Minimize the finish bound of operation
\(j\) with \(F\), and maximize its start bound with \(D-p_j\). Concatenation
is valid because the state fixes both the placed set and the charged cost.
The suffix can wait for any earlier prefix completion. Conversely, every
full schedule contributes a supported edge for each operation.

The minimum finish and maximum start over all its supported edges bound
each operation in every feasible global schedule. Different extrema may
come from different orders. Only these necessary bounds are propagated.
In particular a lower finish bound gives a release for the next job
operation and an upper start bound gives a completion deadline for the
previous one. These bounds may be propagated along the rest of the job
using its positive durations. A window shorter than its duration is a
contradiction. A machine whose windows or cost interval change can be
processed again. All changes tighten integer bounds, so iteration
terminates. Even incomplete propagation would retain the necessary
conditions.

## Branch coverage

A surviving nonsingleton interval is split at an integer threshold
\(t\) into \(k_a\le t\) and \(k_a\ge t+1\). The two children partition the
remaining possibilities. The fixed choice of threshold and machine order
affects running time only. A contradiction discharges a leaf.

A singleton cost profile can survive this propagation because individually
supported starts can be mutually incompatible. The search looks for two
operations on the same machine whose individual earliest placements overlap.
It may split one operation at the integer time immediately preceding the
other's earliest finish. For a start \(s_u\) and cut \(t\), the children
impose \(s_u\le t\) and \(s_u\ge t+1\). This is exhaustive for integer starts.
The first child tightens the completion deadline to \(t+p_u\), and the second
tightens the release to \(t+1\). No particular pair order is assumed.
The integer restriction is safe because the earliest schedule for any
feasible orders is integral and has exactly the same inversion count.

If there is no selected split, or the explicit guards of 100 time splits
on a path or 100,000 time splits overall are reached before a contradiction,
the surviving node is unresolved. The generator writes a marker and exits
with a nonzero status for any such leaf. A tree with every leaf discharged
excludes all totals through its budget. There is no assumption of
monotonicity of feasibility in the **exact** cost.

The tree is a preorder string. An uppercase letter A through O specifies a
zero-based machine, a lowercase letter starting at a specifies its threshold,
then come the lower and upper subtrees. A time split is encoded as
`@u,t,` with decimal fields, followed by the earlier and later subtrees.
Here \(u=30a+j\) indexes machine \(a\) and incumbent rank \(j\), both from
zero. A dot is a claimed contradiction. An exclamation mark means
unresolved. The entries specify only branching. They carry no trusted
assertion of a numerical bound.

## Second implementation

`check.cpp` checks each split in reversed time. The map from an operation
of start \(s\) and duration \(p\) to start \(1782-s-p\), with all chains
reversed, preserves feasibility and inversion counts when the reference
machine ranks are reversed too. This checker uses start intervals. A split at rank \(j\)
uses reversed rank \(29-j\). In the first child the reversed start is at
least \(1782-p_u-t\), and in the second it is at most \(1782-p_u-t-1\). It
charges a pair on its second appearance by counting already placed higher
ranks. In addition to the amount paid, it tracks the number of pairs
crossing from placed higher ranks to unplaced lower ranks. This number
depends only on the placed set. On appending a rank, add its number of
unplaced lower ranks and subtract its number of placed higher ranks.
Paid plus crossing is a valid cost lower bound. The graph is built in
depth-first postorder.

The checker first computes latest times for suffixes, then propagates
earliest completions along extendible edges. It tests the budget by
sorting endpoints and comparing with the increasing 15-component vector
consisting of a zero, six ones, five twos, two threes and a four.
Every sorted feasible cost vector must dominate both the sorted lower
endpoints and this vector, and lie below the sorted upper endpoints.
Trial endpoint changes use these necessary conditions. A checker can
sometimes reject a subtree at its root. Even then it parses all descendants
and rejects unresolved or malformed entries. Otherwise it must establish a
contradiction independently at each dot.
