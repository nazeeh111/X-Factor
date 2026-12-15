# Independent review of the small-residue criterion

14 December 2026

**Verdict. Both targets follow at every depth.** The criterion with one exceptional generator implies the four-primitive case. I found no discrepancy between those targets and the supplied Lean statements. I reviewed the source and did independent mathematics and computation. I did not compile Lean or certify the axiom output.

**Priority remains unestablished.** The reflection and carry accounting already occur in [Yotam Svoray, §4.3, equation (4.8), preprint dated December 9](https://arxiv.org/html/2612.15621v1#S4.SS3). The contribution worth assessing for novelty is the explicit sufficient condition on short residue representations, with the tie rule that lets it work. The four-primitive statement is a corollary. A separate [supplementary proof](EXTENSION.md) also handles $k=5,6$ even though the original sufficient condition can fail there. It has no Lean verification.

## Proof and prior implication

I recorded [the independent argument](DERIVATION.md), [source analysis and families](SCOPE.md), and the first two calculations before reading the proposed proofs. For $n=P-1$, choose a representative in each reachable residue minimizing weight $w$, then raw residue sum $U$, then the exponent vector lexicographically. Keep the representatives with $w<c+m$. The resulting order ideal $A$ satisfies
$$
D=|A|,\qquad L=\sum_{x\in A}\big(q-\lfloor(w(x)+\rho)/m\rfloor\big).
$$
At any wrapping step along a nonexceptional axis, the prefix has residue $r<d_i$, weight at least $3m+r$ and raw sum at least $m+r$. The proposed cheaper representation, or its smaller raw sum in a tie, contradicts prefix minimality. Starting with all exceptional copies therefore eliminates the carries *between* coordinate blocks. Reversal on each coordinate fibre gives $L\ge\sum_{x\in A}\lfloor x_i a_i/m\rfloor$. The shift by $\rho$ affects at most $\rho$ distinct residues. Summing gives $qD\le PL+\rho$. In the four-primitive case take $b$ as the exception and cover $r<k\le4$ by $r$ copies of $m+1$.

The distinction from Wilf is exact. With $m-D$ right primitives, the embedding dimension is $e=P+m-D$ and
$$
W=eL-c=E+(m-D)(L-q).
$$
[Svoray, Theorem A(3)](https://arxiv.org/html/2612.15621v1#S1) already gives the Wilf conclusion for at most four left primitives. Its proof uses the allowance contributed by right primitives. In equation (4.8), each right axis $p$ contributes $L-q+\mathbf1_{p<qm}$. Subtracting $(m-D)(L-q)$ leaves an exact formula for $E$ in terms of the left-axis reflection remainders, the number of right primitives below $qm$, and the mixed carries. [SCOPE.md](SCOPE.md) gives the calculation. With no right primitives prior Wilf results do imply the corresponding Eliahou conclusion. With right primitives they generally do not. The four-generator negative control below makes that limitation concrete.

The order ideal and coordinate summation also have clear antecedents in [Zhai, Lemma 3 and proof of Theorem 1](https://arxiv.org/pdf/1111.2779#page=4). I found no direct theorem in the sources examined asserting this whole residue criterion. This search cannot establish priority, especially for recent or unindexed manuscripts. One additional [December 10 preprint on Wilf certificates](https://doi.org/10.5281/zenodo.25055996) was identifiable through [its indexed abstract](https://aixiv.online/abs/2612.03666), but its primary PDF was unavailable through the web reader. I make no inference from it about the criterion.

[Bacher v11, Conjecture 6.7](https://arxiv.org/html/2604.25051v11#S6.SS2) asks for $E\ge0$ if the *smallest* generator after $m$ is at most $m+6$. The first target covers a subcase with that generator fixed at $m+1$. Neither the second hypothesis nor Bacher's implies the other. The examples with $m=96,k=5$ and $m=175$ below separate the two hypotheses. Even the extension through $k=6$ leaves the general conjecture open. [Bacher §6.3](https://arxiv.org/html/2604.25051v11#S6.SS3) reports an unconditional search to conductor 200 and conditional searches to 320 and 400. The 400 search assumes Conjecture 6.7.

## Model audit

| Source | What the text establishes |
|---|---|
| [Representatives.lean, lines 24–56](../../Representatives.lean#L24) | $m>0$, $m<c$, $c+\rho=qm$ and $\rho<m$ force precisely the required depth and padding. The exceptional index in `Cover` forces a nonempty list. Every exponent vector is tested, so reachability has no cutoff. The witness has the required ordinary raw sum, stronger than a modular equality. |
| [Semigroup.lean, lines 8–25](../../Semigroup.lean#L8) | Closure, zero, all integers from $c$ onward and the gap at $c-1$ give an actual numerical semigroup with canonical conductor. The left-primitive equivalence implies membership of $m$ because $m<c$, and the lower bound on positive members makes it the multiplicity. Conversely an actual semigroup in the question supplies all these fields by enumerating the other left primitives once each. |
| [Semigroup.lean, lines 48–147](../../Semigroup.lean#L48) | Every generated member lies in $S$. Strong induction gives the converse below $c$. Each positive summand of a threshold decomposition is below $c$, and every generated threshold member splits because each individual generator is below $c$. This establishes both directions for $D$. The left count includes zero and the primitive count uses injectivity. |
| [Representatives.lean, lines 58–142](../../Representatives.lean#L58) and [Counts.lean, lines 18–99](../../Counts.lean#L18) | The raw sum is compared before the vector. Positivity places every candidate of weight below $c+m$ in the finite box. The selected representative is globally minimal. The lift bijections and level bound justify the natural-number subtraction and the half-open endpoints. |
| [Carries.lean, lines 28–128](../../Carries.lean#L28) and [Reflection.lean, lines 23–87](../../Reflection.lean#L23) | Nonexceptional steps cannot wrap, including ties. Removing them by induction leaves the exceptional block intact. Residue injectivity pays for the shift by $\rho$. Reflection is an involution on each fibre. The conclusion is the equivalent inequality $qD\le PL+\rho$, avoiding a truncated subtraction for $E$. |
| [Families.lean, lines 16–59](../../Families.lean#L16) and [Check.lean, lines 7–51](../../Check.lean#L7) | The family helper is sufficient under its common-divisor assumptions. The external four-primitive theorem quantifies directly over membership and decompositions. Its $m>1$ is automatic because a semigroup containing 1 has conductor zero. The source includes axiom-print commands, whose results I did not inspect. |

The second-largest-residue formulation in [idea.md](idea.md) is equivalent to `Cover` for the stated nonempty list. Reachable residues are exactly the multiples of $g=\gcd(m,a_1,\ldots,a_n)$ modulo $m$. This follows since a finite submonoid of a group is a subgroup. Exempting a largest residue minimizes the cutoff, and the zero vector covers zero. The weighted bound reduces to $\sum y_i\lfloor a_i/m\rfloor\le3$. This equivalence is mathematical and is not separately formalized in the inspected modules. With an empty list the informal default cutoff would be vacuous, while `Cover` requires an index. The question explicitly requires a nonempty list. The last paragraph of the idea proposes further investigation and supplies no additional proved characterization.

## Discriminating examples

Here a subscript $c$ on the generator list means adjoining every integer at least $c$. Every listed conductor was checked by testing the gap at $c-1$.

| Left generators | $c$ | $q,\rho$ | $L,D$ | $E$ | $W$ | Purpose |
|---|---:|---:|---:|---:|---:|---|
| $96,97,100,191$ | 570 | 6, 6 | 58, 25 | 88 | 3780 | At weight 291 the equality $100+191=3\cdot97$ needs the tie rule. Straight lex on increasing generator order can choose the carrying pair. |
| $96,97,101,191$ | 570 | 6, 6 | 64, 29 | 88 | 3974 | Raw residue 4 needs four copies of 97. This lies outside the short-residue test despite $\gamma_1=m+1$. The preferred representatives have four mixed carries in total. |
| $192,194,200,382$ | 1140 | 6, 12 | 58, 25 | 94 | 8778 | Only even residues are reachable. Requiring all residues would lose this case. |
| $175,351,352,353,524$ | 1218 | 7, 7 | 39, 12 | 118 | 5334 | Five left primitives and $\gamma_1=2m+1>m+6$. |
| $5,7$ | 24 | 5, 1 | 12, 5 | 0 | 0 | Equality needs the padding term. |
| $14,22,23$ | 56 | 4, 0 | 13, 10 | −1 | 35 | Known negative control from [Bacher, Figure 1](https://arxiv.org/html/2604.25051v11#S2.SS1). |
| $100,170,172,175$ | 600 | 6, 0 | 49, 34 | −8 | 2830 | Four left primitives alone do not suffice. See [Almirón and Moyano-Fernández, Example 4.9](https://arxiv.org/pdf/2104.03793#page=10). |

For unbounded depth, take $m=16t$, $c=t(m-1)$, $G=(m,m+1,m+4,2m-1)$, $t\ge6$. For unbounded left primitive count as well, take $h\ge3$, $t\ge h+3$, $m=(h+2)^2t$, $c=t(m-1)$ and $G=(m,2m+1,\ldots,2m+h,3m-1)$. In both families $q=\rho=t$ and $PL<c$. [SCOPE.md](SCOPE.md) proves the conductor and primitive claims, and checks the restrictions of [Eliahou, Theorem 7.1](https://ems.press/content/serial-article-files/32312#page=21), [Eliahou and Marín-Aragón, Theorem 3.1, Proposition 3.2 and Theorem 4.1](https://arxiv.org/pdf/2006.01480#page=9), [Bacher, Theorems 2.1 and 2.3](https://arxiv.org/html/2604.25051v11#S2.SS2), and [the concentration criterion](https://arxiv.org/pdf/2104.03793#page=8). These criteria do not cover the two families in full. Their large embedding dimension does suffice for [Eliahou's Wilf theorem](https://arxiv.org/abs/1909.03699).

## Independent computation

The Python checks use only the standard library and ordinary integer arithmetic. Run in this directory with assertions enabled.

```sh
python3 -B check.py | cmp checks.json -
python3 -B four_scan.py | cmp four_scan.json -
python3 -B extension_scan.py | cmp extension_scan.json -
shasum -a 256 -c INDEPENDENT.sha256
shasum -a 256 -c REVIEW.sha256
```

* [check.py](check.py) enumerated all 5,322 canonical semigroups with $m<c\le22$. Of these, 304 met the first target and 2,478 met the second. There were 55 equality cases under the second hypothesis. It counted primitive and threshold decompositions directly by pair sums and compared them with ordered shortest paths and raw-residue dynamic programming. The discriminating examples are recorded in [checks.json](checks.json).
* [four_scan.py](four_scan.py) covered every admissible $b,c$ for $m\le48$ and $2\le k\le4$. The pair $m,m+1$ ensures $c\le m(m-1)$. This gave 1,341,000 cases including 329,512 with $c>400$ and 1,076,466 with $b>2m$. All had $E\ge0$. [The data](four_scan.json) include minima by $k$.
* [extension_scan.py](extension_scan.py) covered 1,664,845 cases for $m\le64$, $k=5,6$, including 27,082 with mixed carries. [The data](extension_scan.json) include $\langle15,16,21,28\rangle_{56}$, where three extra units are needed by the supplementary estimate. An initial test incorrectly required one blocked direction to have a singleton fibre. The proof needs only a top, which can have a predecessor. I corrected that assertion and reran the full scan.

These are finite consistency checks. The proof supplies the all-depth result. The first two successful runs used about 0.72 and 8.64 single-process CPU seconds, and the extension used 5.75 seconds on Python 3.14.7. A discarded assertion run used about 2.99 seconds. All three successful outputs matched byte for byte on rerun using 15.86 further CPU seconds. Total measured calculation time including the failed assertion and reruns was about 34 single-process CPU seconds. No Lean build was run in this review.

## Integrity and limits

The source question was checked against Stack+ packet `046ff7f7cbd6ad16a41261c03750b72e531587d5eec3f24c58f3726d7abba807`. The pre-inspection checksum manifest [INDEPENDENT.sha256](INDEPENDENT.sha256) had digest `5aac0c5ef8f83bcffbd17713845859070fc0d939a0f76a3667f88ff7099e6732` before the proposed materials were opened. The nine input digests are in [INPUTS.sha256](INPUTS.sha256), verifiable when the sibling input folder is present. The supplementary proof and scan were written after inspecting the proposed material. Checksums identify the reviewed files and permit comparison. They provide no independent timestamp or publication priority.
