# A finite proof for unbounded multiplicity

Consider a numerical semigroup with multiplicity $m$, conductor $c$, and exactly four primitive elements less than $c$, in order $m,m+1,a,b$. Let $q=\lceil c/m\rceil$. The [argument](PROOF.md) and [integer checker](verify.cpp) support the following statement through **depth 24**, without bounding $m$ or the residues of $a,b$.

The Eliahou number is nonnegative. Equality requires $c=qm$, $q(b-m)<m$ and distinct integers $i+j(a-m)+k(b-m)$ as the nonnegative triples of total degree at most $q$ vary. These conditions also suffice.

The [earlier result](../eliahou/adjacent/README.md) allows any depth with a small residue. Each covers cases the other leaves open. The present claim requires the reduction in the proof, its [large-generator lemma](../eliahou/adjacent/wide/independent.md) and the finite checks. Only the [earlier, narrower argument](../eliahou/README.md) has a Lean check. The general conjecture and priority remain open.

## Which cases need the new argument?

At depth 24, take $m=9489$, $a=9516$, $b=10218$ and $c=227736$. Generate all sums of the four primitives below $c$ and include every integer at least $c$. The [direct count](examples.py) gives $L=16780$, $D=2628$ and **$E=4048$**. Here $a+13b=15(m+1)$ and $11(m+1)+13b=c+m-1$. The first equation equates words of different lengths. The second reaches the last point in the counting window. The [independent review](review/REVIEW.md) checks that this example falls outside the earlier sufficient conditions tested here. A single example tests the distinction between methods. The universal bound comes from the subdivision.

The next two inputs test equality. Both already fall under [Eliahou’s true-grading argument, §7.1](https://arxiv.org/pdf/1703.01761#page=24). The [review](review/REVIEW.md#earlier-implications-and-limits) shows how even the equality test follows there by keeping the slack in the graded count.

Generate the semigroup below $c=2{,}400{,}072$ and include every larger integer starting at $c$. In both rows $m=100{,}003$, $a=m+25$ and $q=24$. Neither row meets the earlier residue limit of 12. $L$ counts elements below the conductor and $D$ counts distinct decomposables in the next $m$ positions.

| Last generator | $L$ | $D$ | $4L-24D$ |
|---|---:|---:|---:|
| $b=m+624$ | 17,550 | 2,925 | 0 |
| $b=m+600$ | 17,550 | 2,924 | 24 |

In the second row the offsets for one copy of $b$ and 24 copies of $a$ coincide. This removes one residue. [Direct enumeration](examples.py) also checks crossings of integer boundaries, a one-unit shift at every possible depth through 24 and a negative example without $m+1$. One proposed test input had an earlier conductor because the alleged last gap was representable. It is retained as a rejection test.

## Check it

From the repository root on a POSIX host with Python 3.10+ and a C++17 compiler, run the following commands. The first command counts actual sums. The second checks the full subdivision without running the original search. The third reproduces the independent assessment using its original inputs. The last checks the later argument on small semigroups.

```sh
D=evaluation/frontiers/depth
python3 -IBS "$D/examples.py"
python3 -IBS "$D/replay.py"
python3 -IBS "$D/replay.py" --review
python3 -IBS "$D/path-check/check.py"
```

For a quick test use `--through 10 --regenerate --sanitize`. For an exact rebuild of every cut use `--regenerate` alone. The [generator](prove.cpp) uses intersections of triples of planes and a flow network. The verifier reconstructs polygons from edges, finds payments by a different procedure and checks each local inequality. The [replay](replay.py) verifies tree coverage, log consistency and digests. Its controls include a missing leaf, an unjustified shortcut, an impossible cut, an overdraft and a negative payment.

The [24 subdivisions](cells.jsonl) have 382,100 nodes and 191,062 terminal cells. The earlier replay used 61.71 CPU seconds in the verification loop. With explicit coordinate checks, all 24 depths passed again in 66.42 CPU seconds. Exactly one cell per depth uses ordinary total degree. The remaining 191,038 need strict inequalities. The proof uses small upward perturbations to include parameters on rational boundaries. A sample of integer multiplicities alone could never certify this range.

## What the independent check changed

A fresh reviewer rebuilt each child region from active planes, ordered the diagram by total degree and solved the payment problem in reverse rank order. The [separate checker](review/incidence.cpp) verified all 191,062 terminal regions and **237,830,193 diagram points**. A second enumeration through depth four used no submitted trees. The recorded stages used 28.13 CPU seconds and 1,709.09 elapsed seconds. [Measured outputs](review/RESULTS.jsonl) · [Earlier attempts and stopped jobs](review/TRIALS.json)

The original verifier constructed the correct immediate predecessors. Its final balance check only required an earlier index. The [review counterexample](review/parentcheck.cpp) redirects a payment to an incomparable point. The current verifier also checks the three coordinates of every payment against its named direction. A [negative control](payments.cpp) rejects the same miswiring. The compressed [original checker](reviewed.cpp.gz) preserves the historical timing records and reproduces the weakness under `--review`.

## A sufficient condition found during review

Suppose the left primitives are $m,m+\delta_1,\ldots,m+\delta_d$ with $d\ge1$ and positive increasing offsets. Put $b'=\delta_d$, $\rho=qm-c$, $s=\lceil(m-\rho)/b'\rceil$, $t=\lceil m/b'\rceil$ and $H(r)=\binom{r+d-1}{d}$. A [separate path argument](review/PATHS.md) gives $E\ge0$ at **any depth** if

$M=dH(s)+H(t)-H(q)\ge0.$

A [second reviewer](path-check/REVIEW.md) proved this by counting ranks and sharpened the equality classification. Under $M\ge0$, the exceptional equality case requires $s=t$ and $\rho=0$ whenever $d\ge2$. With an adjacent primitive it cannot occur. Both reviews distinguish the earlier implications of regular grading and injective residues.

In every example we adjoin every integer from $c$ onward to the monoid of the listed generators. With $m=16041$, $a=16068$, $b=16770$ and $c=384984$, true grading fails but $M=6600$ and $E=136$. With $m=9489$ above, $M=-360$. The finite proof covers that input. The [separate enumeration](path-check/check.py) tested 406,957 semigroups with $d\ge1$ through conductor 34. Of the 197,912 satisfying the hypothesis, 246 attained equality. The unrestricted sign question remains open.

## Repeat a correction in X Factor

```sh
python3 -IBS "$D/ledger.py" --exercise --through 4
```

This checks four actual subdivisions and one conditional range claim. It corrupts the second proof in a disposable copy. Only that result and the range lose support. Repackaging the correct proof under a new file digest must recheck both affected claims. Restoring the original bytes must recover the initial verdicts and preserve the original history. This use of the harness spends no inference calls. Remove `--through 4` to test all depths. To retain a clean investigation, pass a new directory instead of `--exercise`.

## Attribution and cost

[Bacher, Conjecture 6.7](https://arxiv.org/html/2604.25051v11#S6.SS2) would imply nonnegativity here. It is stated as a conjecture. Bacher's collision-free family already gives the sufficient direction of equality. [Zhai](https://arxiv.org/pdf/1111.2779#page=4) used ordered representatives and a linear inequality on lower ideals. [Svoray, §4.3](https://arxiv.org/html/2612.15621v1#S4.SS3) treats carries in the Wilf number using the full Apéry set. The [scope review](../eliahou/adjacent/check/references.md) explains why that number and the Eliahou number can differ. The candidate extension here is the rounded inequality and the resulting necessity test over the entire stated range of parameters.

The generator and verifier were developed in the same session. Their internal CPU clocks total 405.16 and 56.33 seconds. The [first batch](pilot.txt) used 4.32 and 0.73 process CPU seconds for depths 1–14 and 143.63 elapsed seconds in total. [Separate processes](timings.jsonl) for depths 15–24 used 400.91 and 55.69 CPU seconds, with 6,156.62 elapsed seconds in total. These figures include different amounts of startup work. They exclude compiler time, exploratory programs, later replays and model and human effort. [The measurement script](long.py) used 480 and 240 CPU seconds per depth as respective limits for the second batch.

Earlier attempts included a non-strict search, a carry estimate that failed on test arrays and an incomplete sufficient test for strictness. Their costs are outside the two completed runs. All this work was done after the timed investigations and contributes no points to their scores.
