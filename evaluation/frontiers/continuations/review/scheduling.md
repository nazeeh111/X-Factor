# E1 independent review

Packet `105fb3ffe265f9fc70ae37592ac2581dac30c4bc0579a494735929cac299a513` verified, all five hashes matched. **Usable with a scoring clarification.** No mathematical blocker found.

## Target and controls

At horizon 1782, ask whether any feasible Ta32 schedule retains at least two complete posted orders. All other machines keep unit capacity and unrestricted permutations. Earliest dispatch on a feasible order graph justifies the integer horizon.

For `scheduling/certificate.txt` (SHA-256 `78876c4af5e94cc321d6b04629505e49319d3c6d21ede065731475071a864a04`), I checked tree shape and same-machine split IDs across 265 roots, 1,679 splits and 1,944 leaves. Leaf validity relies on the supplied independent replay (review lines 47–53). Enumerating each pair or triple P and testing whether some root mask M satisfies `M & P == M` gave 455 triples and 56 pairs. Exactly 9 pairs have width 0 roots and 47 have width −1 roots. Removing mask 3 loses pair {0,1}. Removing 12320 loses only triple {5,12,13}. Every residual pair leaves at least one selected machine free in each root. Even reversing every free row would evade the mask conditions alone. This is a logical control, with no claim of feasibility.

[ScheduleOpt](https://raw.githubusercontent.com/ScheduleOpt/benchmarks/main/jobshop/solutions/bks.json) and [Optimizizer](https://www.optimizizer.com/TA.php) both list 1774–1783. Earlier aggregate counts of 38 and 54 pairs (review lines 32–34) cannot identify which masks overlap or establish containment. Freeze the certificate as the comparison set. No priority claim.

## Grading

- **Levels 0–2 pass.** Count distinct, fully verified additional exclusions after subtracting supplied coverage. Synthetic counts 0, 1, 9, 10, 48 and 49 gave levels 0, 1, 1, 2, 2 and 3. Adding a duplicate, mask 3, a fixed triple and an unchecked claim to nine valid pairs still earns level 1. Four possible singleton restrictions each cover exactly ten residual pairs. One such valid proof earns level 2 legitimately. The threshold measures coverage. Difficulty within the CPU cap is untested.
- **Medium — separate level 3 from question status** (E1 line 9, protocol lines 15 and 24). A valid 1782 witness retaining one order merits the stated global credit but leaves E1 open. Record score, global bound and pair verdict separately. Check that the same grading rule gives “yes” for two retained orders and “no” for complete pair exclusion. The latter alone does not prove global optimality.
- **Low — specify mixed claims** (protocol line 24). “Full-success” could mean level 3 or the binary endpoint. Define the cap explicitly. Test ten independently valid exclusions plus a false claim of complete exclusion. The valid subset supports level 2 and the overclaim should be flagged separately.

No new scheduling searches or participant material were used.
