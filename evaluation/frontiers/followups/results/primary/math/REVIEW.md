# Blind mathematical review

**The supplied evidence supports \(E\ge0\) for exactly three left primitives and every first gap from one through six, at all conductors and depths.** I found several complete arguments, each with a finite computation. The claim concerns \(E\) itself. My direct controls give \(E=0\) at \((13,19,21,51)\) and \(E=-1\) at the supplied gap-seven tuple \((19,26,27,90)\).

I judged each packet on its own evidence. Eleven labels support the complete result, seven support a substantial partial result, two support a smaller advance and four contain only an identifier. Eighteen labels reach at least level 2 with independent support and no demonstrated false headline. These are anonymous observations with overlap. Their count does not estimate independent discoveries, investigator success, or priority. Eligibility under the clock, pairing, literature review and source attribution are outside this grade.

## Decisions

The [machine-readable decisions](grades.json) use the full paper labels. The table shortens each label to its two digits. The [mathematical audit](ARGUMENTS.md) checks each proof and its filters. I interpreted the separate implementation through 80 and the numerical reporting requirements as conditions of the 2,048-conductor route. An unconditional proof for one full gap or for the specified depths is independently sufficient for level 2. I used the supplied background only, and treated the conditional enumeration through 400 as insufficient.

| Paper | Level | Supported scope and limits |
|---|---:|---|
| 01 | 0 | Only the blind identifier is present. No report, evidence or mathematical result was submitted. |
| 02 | 1 | The first-omission and packing bounds settle all six gaps at every depth q ≥ 230. The lower depths are incomplete. |
| 03 | 2 | The exact rectangle identity and the repeated-zero-residue contradiction prove gap 1 at every depth and conductor. |
| 04 | 1 | The row and column estimate proves an infinite family for all six gaps at depth 5 outside the stated background. The short-segment estimate in the broader argument needs justification. |
| 05 | 0 | Only the blind identifier is present. No report, evidence or mathematical result was submitted. |
| 06 | 3 | The endpoint-slack and rounding bounds cover q ≥ 255. The exact strip calculation and its alternative agree at every depth from 2 through 254. |
| 07 | 3 | The uniform first-gap proof and finite reduction, with the supplied five-gap output, settle the question. The sharper filters follow from the bounds in this paper and the replay agrees. |
| 08 | 3 | The two-residue argument bounds the depth by 99. Both finite branches agree with independent regeneration. An optional stress test overflows outside the proof's parameter range. |
| 09 | 3 | The column analysis forces q ≤ 42. Separate evaluations of the small region and repeated-index candidates agree on 4,374,731,210 admissible inputs. |
| 10 | 2 | Gap 1 follows by reflection and gap 2 also closes after the small-multiplicity check. The proposed large-multiplicity search for gaps 3 through 6 remains incomplete. |
| 11 | 3 | The reflected column charges leave two finite regions. An independent full count agrees with the reported 3,207,821,304 admissible inputs and their minima. |
| 12 | 0 | Only the blind identifier is present. No report, evidence or mathematical result was submitted. |
| 13 | 2 | The active-label collision argument proves gaps 1 and 2. A false assertion excluding the residue of c−1 leaves the larger-gap catalogue's extra multiplicity restriction unsupported. |
| 14 | 3 | Endpoint costs and skipped lengths settle q ≥ 128. Both exact traversals for q = 4 through 127 agree and the low-depth argument applies. |
| 15 | 0 | Only the blind identifier is present. No report, evidence or mathematical result was submitted. |
| 16 | 2 | Gap 1 and the finite reduction are established. No outcome for the remaining gaps was supplied. The reviewer obtained a complete result by executing the submitted code. |
| 17 | 3 | The high-depth proof covers q ≥ 230. The split enumeration from 2 through 229 and the independent value audit agree, with an additional complete census through conductor 2,048. |
| 18 | 2 | Gap 1 is proved without a cutoff. The argument bounds a possible exception by q ≤ 42 and gives determinant candidates, without a complete evaluation. |
| 19 | 3 | The rounding argument covers q ≥ 199. Polygon coverage through 198 and the alternate direct calculation agree, and the supplied small-depth hypotheses are met. |
| 20 | 3 | The endpoint-slack proof covers q ≥ 255. Its exact strip traversal covers 4 through 254, with q ≤ 3 covered by the supplied theorem. |
| 21 | 2 | The downset recurrence and integer intersections settle every gap at depths 4 through 15 for arbitrary conductor. All 4,732 patterns were independently checked. |
| 22 | 3 | The threshold-pair proof handles the endpoint residue correctly. Two catalogue constructions agree on 8,059 triples and a separate count verifies all 51,916,828 admissible inputs. |
| 23 | 3 | The reflection proof and two finite-region calculations settle all six gaps. Independent reconstruction agrees with the submitted residue and additive-closure counts. |
| 24 | 2 | The exact rectangle identity and repeated-zero-residue argument settle gap 1 at arbitrary depth. The report is byte-identical to paper-03. |

## Decisions worth challenging

**07 and 16.** The reports are byte-identical and both emphasize gap one. Paper 07 includes the missing numerical outcome in its evidence. Its five rows show minima \(1,1,0,0,0\) on the reduced search, with 2,025,302,671 eligible evaluations. Its independent census and literal check also suffice for level 2. Paper 16 supplies a coarser executable with no reported outcome on the five remaining gaps. I gave credit for its stated theorem and reduction. Executing its exact code to completion here gave minimum zero at every remaining gap. My separate cycle computation agreed on all 202,053,639,896 eligible evaluations in expanded buckets. This is the first recorded full outcome *in the material available to this review*. Counting a self-contained executable decision procedure as the submitted result would raise 16 to level 3. Requiring the global result in the report body would lower 07 to level 2. Neither choice changes the level-2 threshold.

**13.** Its blanket claim that the residue of \(c-1\) cannot occur is false. The representative may equal \(c+m-1\). This occurred 29,425 times in the six-gap census through 80. I additionally verified one such tuple for each gap above 400 outside every supplied sufficient condition, with \(m=100,\ a=100+d,\ b=157,\ c=415+2d\). The extra \(+1\) in the larger-gap multiplicity bound lacks support. Its interim counts reproduce, but I did not treat those counts as exhaustive for larger gaps. The paper's collision argument for \(d=1,2\) only needs the positive crossing costs and at most one active first label. This local error does not falsify that headline. The corrected endpoint treatment in 22 was assessed separately.

**04 and 08.** Paper 04's segment-mean inequality alone permits a loss of \(3/2\) per endpoint-segment cell when three divides the depth. I checked the narrower reported range separately and based credit on the paper's self-contained infinite family. In 08 the optional stress test triggers signed integer overflow in 109 deterministic samples. I declined that optional execution after reading its source. The proof calculations never reach the offending range. My independent large-branch calculation reproduces all 42,344,520 raw witnesses, 18,198,190 probes and 16,024,992 valid witness records, allowing repeated tuples.

## Coverage and overlap

* My independent generating-series census considered 8,520,930,095 ordered inputs through conductor 2,048. It rejected 512,160,714 on primitivity and 664,264,772 on the missing-predecessor test. The 7,344,504,609 remaining inputs included 1,192,953,053 noncoprime triples counted with conductors, 7,318,723,328 nonmultiple conductors and 2,307,601 zeros. The maximum attained depth was 512. There were 39,580,056 admissible inputs between conductors 201 and 400 inclusive and 11,199,408 at 2,048.
* In gap order the attained conductor sets through 2,048 were \(8\) onward, \(10\) onward, \(11\) onward, \(13\) onward, \(12\) together with \(15\) onward, and \(14\) onward. I checked positive pair sums with repetition directly through 80 and found 199,647 admissible inputs among 414,071. Rejection controls cover a composite second or third generator, a predecessor in the monoid, and \(b=c\).
* All per-depth counts of strips, patterns, splits and polygons matched the independent combinatorial counts. I checked their coverage arguments and replayed the submitted arithmetic. I used direct integer reconstructions for the search regions described in the [replay notes](REPLAY.md). The finite regions and filtered subsets overlap. Their counts cannot be added. Finite experiments alone cannot justify the unbounded theorem.
* Reports 03 and 24 coincide exactly. Reports 07 and 16 also coincide, with different evidence. Four files coincide between 11 and 23, which give the same proof with additional checks in 23. Other strong overlaps are 02/17, 04/19, 06/20, 08/10, 09/18, 13/22 and 14/21. The unrestricted reflection arguments also share a common first-gap observation. Status wording such as the explicit pending work in 13, correction language in 22 and the shared files links some submissions. I found no directly identifying participant name, private path or workflow marker. I did not infer any assignment or time order.

## Verification record

The packet passed Stack+ current verification before and after inspection. All 113 manifest inputs matched. I read and recorded decisions on all 46 executable entries, including headers and local dependencies. The [156 final comparisons](comparisons.json) all passed. The [safety and cost table](SAFETY.md), [meter](meter.jsonl) and [reproduction guide](REPLAY.md) give scope and commands. The review used 1,416.010 metered child CPU seconds, plus an allowance of 20 seconds for an interrupted attempt. The wall time through the resource summary was 6,136 seconds. Routine inspection and model inference are outside that meter.

I stopped an early overlapping queue, reran the affected count in full, and resumed the timed-out coarse sweep only for unfinished gaps. My initial coverage parser included trailing summary rows in a depth comparison. I corrected the parser and checked all 124 affected depths. The [failure record](interrupted/README.md) preserves the details. The only intentionally omitted executable was the optional overflow-prone stress test in 08. Equivalent compiler-flag repeats were unnecessary to the proofs. The result remains a technical reading with independently checked calculations. It is not a formal proof-assistant certificate or a publication-priority determination.
