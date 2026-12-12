# Independent review of the robust policy comparison

**Verdict.** The scores on the fixed panels, public selection and cost arithmetic reproduce. FunSearch has the highest mean across its six assigned trials, 942,614 ppm. The direct host leads S1 and frozen X Factor leads S2. Omitting block 1, 2 or 3 puts AutoResearch, frozen X Factor or FunSearch first, respectively. This archive supports a description of the scheduled runs. It gives weak evidence for choosing a generally better research workflow.

Review packet `d9c00458ae6191dc6da6f5b53b8d1084447ccac07655d7330f9ff52831652a76`. The packet and current policy files were checked before inspection. All paths below refer to the pinned files under `evaluation/policies/`. The review uses no outside sessions, private trial data, network, new primary runs or evaluation of rejected programs on the hidden population.

## What the comparison measures

Each arm gets eight proposals and 900 seconds in each of three matched blocks on two tasks. S1 selects six rows and loses one. S2 selects seven and loses two. Both reuse the same 12 training and 48 held-out boards. The objective is the minimum determinant among all possible five-row survivors divided by the best achievable minimum on that board. Floor each ratio in ppm, then floor their mean. This distinguishes an average of adversarial scores from a guarantee on every board.

Keep the earliest highest training score starting at `d`. Invalid attempts spend a slot. Preserve failures and charge interrupted trials as specified. Evaluate only the seed and strict public incumbents on the holdout. Report the selected incumbent at four proposals, at 300 seconds and at closure, as well as the first time any incumbent reached 950,000 held-out ppm. A successful improvement is a final held-out mean above the task's seed. These are the rules used here.

## Results on the scheduled windows

All 30 scheduled identifiers and their opening order match. Scores below are ppm in block order. Means and differences in tables are rounded after aggregation.

| Assigned workflow | S1 blocks 1, 2, 3 | S2 blocks 1, 2, 3 | Mean | Gain over seed | Held out minus training | Hits / 288 | Worst panel |
|---|---|---|---:|---:|---:|---:|---:|
| Direct | 955380, 960532, 956022 | 665216, 913119, 934445 | 897452 | 139326 | −25478 | 163 | 80341 |
| Frozen X Factor | 937799, 953554, 953554 | 937949, 921820, 934744 | 939903 | 181777 | −33400 | 180 | 567888 |
| Revised X Factor | 851036, 967280, 959855 | 932454, 920317, 922587 | 925588 | 167462 | −17678 | 167 | 230191 |
| AutoResearch | 851036, 956022, 958624 | 922587, 939499, 928658 | 926071 | 167945 | −16842 | 164 | 230191 |
| FunSearch | 955346, 955346, 954861 | 922587, 939107, 928439 | 942614 | 184488 | −45139 | 184 | 589121 |

The seed's held-out means are 851,036 in S1 and 665,216 in S2. The 858 exact hits among 1,440 panel scores repeatedly count the same 48 regressor sets. No incumbent was undefined on the released population. No aggregate threshold implies a 95% guarantee on every panel.

| Assigned workflow | Valid / attempted | Improved / 6 | ≥95% at four, 300 s, closure | Ever ≥95% | Charged s | Charged s / improvement | Assigned s / improvement |
|---|---:|---:|---|---:|---:|---:|---:|
| Direct | 35 / 36 | 5 | 3, 2, 3 | 3 | 2730.05 | 546.01 | 1080 |
| Frozen X Factor | 43 / 43 | 6 | 2, 2, 2 | 3 | 1698.55 | 283.09 | 900 |
| Revised X Factor | 33 / 33 | 5 | 2, 2, 2 | 2 | 1898.02 | 379.60 | 1080 |
| AutoResearch | 40 / 40 | 5 | 2, 2, 2 | 2 | 3347.62 | 669.52 | 1080 |
| FunSearch | 44 / 44 | 6 | 3, 3, 3 | 3 | 3670.50 | 611.75 | 900 |

Of 240 authorized slots, 196 attempts were recorded, 195 were valid and 89 became new incumbents. There were 36 ties with the then-leading training score in 18 trials, including ties at the final maximum in 15. All kept the earlier policy. The 13 first crossings were all in S1, ten at proposal one, two at proposal two and one at proposal three. Eleven had crossed by 300 s. In frozen S1 block 1, proposal two crossed at 650.693 s with 963,463 ppm, then proposal three improved training from 966,842 to 987,998 while reducing transfer to 937,799. Thus 13 ever crossed and 12 ended above threshold. Of 31 S1 incumbents including the seed, 25 reached 95%. None of the 44 in S2 did.

**Failures and exposure.** There were 22 budget stops, one exact training optimum at proposal eight, four deadlines, one voluntary finish, one missing request and one interruption. Three fallbacks were correct.

- Revised S1 block 1, `75be2d1d936b`, has a missing request at 252.793 s and no proposal. The receipt does not identify the cause.
- AutoResearch S1 block 1, `79e0dd4f5887`, reached 900 s without a proposal or recorded commit.
- Direct S2 block 1, `0bdcc9113477`, submitted only `--help`. The console treats a single unrecognized argument as a proposal. The invalid attempt at 105.044 s received feedback. An interruption left integrity incomplete and the trial was charged 900 s. No valid result was discarded here.

Other deadlines left frozen S1 block 1 with three proposals, direct S1 block 1 with three and revised S2 block 1 with one. FunSearch S1 block 1 ended voluntarily after four. No unmatched trial or late feedback flag was observed. These data show what the controller recorded. They cannot establish every message was read.

**Costs.** The 27 improvements cost 13,344.75 charged seconds and 27,000 assigned seconds in total, or 494.25 and 1,000 seconds per improvement. Waiting summed to 27,647.15 s and setup to 136.57 s, including 7.77 setup CPU seconds. The 29 observed run CPU and closure values sum to 71.70 and 16.33 s respectively. Direct's interrupted values remain unknown. The 227 feedback records total 719,804 serialized bytes, with 633,396 raw prompt bytes. Prompt bytes count only the controller's method packet or sampler field. Frozen, revised and FunSearch contributed 343,268, 265,463 and 24,665 prompt bytes respectively. The zero entries for the direct host and AutoResearch exclude their task and method reading. Process CPU covers the controller and its observed child processes. Hosted reasoning tokens, total model input, solver-side compute and monetary cost cannot be derived. Charged seconds are additive across windows that sometimes overlapped.

## What changes the interpretation

**High significance for ranking — uneven opportunity across times.** The first seven openings produced 12 attempts out of 56 and all seven ended short of eight. After an 8,409.84 s gap following the seventh charged close, 23 openings produced all 184 attempts. Median time to first feedback was 20.35 s versus 3.29 s. Median first recorded proposal among windows with attempts was 428.81 s versus 27.47 s. There were 37 overlapping pairs of charged windows and peak concurrency of three. The full interruption charge may extend beyond actual activity. These observations do not identify what caused the gap or latency.

The six paired frozen-minus-revised differences are +86,763, −13,726, −6,301 on S1 and +5,495, +1,503, +12,157 on S2. The 14,315 ppm overall frozen lead depends heavily on the revised missing request. Direct beat FunSearch on four of six pairs despite a 45,162 ppm lower mean. The direct interruption alone contributed −257,371 to the sum of the six differences. Each sensitivity below preserves complete task pairs. None replaces the registered result.

| Blocks retained | Direct | Frozen | Revised | AutoResearch | FunSearch | Leader |
|---|---:|---:|---:|---:|---:|---|
| 2, 3 | 941030 | 940918 | 942510 | 945701 | 944438 | AutoResearch |
| 1, 3 | 877766 | 941012 | 916483 | 915226 | 940308 | Frozen |
| 1, 2 | 873562 | 937781 | 917772 | 917286 | 943097 | FunSearch |

Dropping only the general family of panels also reverses FunSearch and frozen, to 939,556 and 940,432 respectively. Omitting the same one board from both tasks leaves FunSearch first in 47 of 48 checks. Removing zero-based board 42 puts frozen first by 1,828 ppm. On that S1 board frozen scored 567,888 in all three blocks and FunSearch hit 1,000,000 each time. Both hit 1,000,000 in S2 there. The count of 12 trials above threshold is unchanged in all 48 checks. **Resolving evidence** would be more matched blocks on fresh committed cases, with each workflow represented across the same execution conditions and independent time, access and interruption records. Preserve the failed assignments in this release.

**High significance for what is being tested — a shared short solution.** With one choice remaining after candidate \(i\), feature `b` already equals the largest possible final `w` over every remaining \(j\). Maximizing `b` at the penultimate choice and `w` at the last therefore solves the remaining pair exactly for the chosen prefix. Every valid proposal attained this conditional optimum in all 2,340 public traces. All 1,296 final nonfallback hidden traces also attained it. The early prefix carries most of the challenge.

The single rule `d if k<5 else b if k<n else w` already appears as a public incumbent in each task. In S1 the equivalent recorded spelling is `d if k<5 else b if k==5 else w`. It maximizes volume at each of the first four steps, then uses the supplied lookahead and the terminal risk. The rule's 48 ordered paths exactly match an incumbent in 12 S1 and six S2 trials. It scored 963,463 and 943,565 ppm, averaging 953,514, with worst panels of 672,828 and 675,762. One of 30 final assignments beat it on its own task. This is a retrospective diagnostic using existing witnesses. It was not a registered sixth arm and its cost cannot be compared as one. **Resolving evidence** would come from freezing this baseline ahead of fresh cases and testing how much remains when the supplied lookahead changes.

**High significance for selection — training gains can mislead.** After the first public improvement, 36 of 62 further improvements decreased transfer, 25 increased it and one tied. All five arm means were lower at closure than at the registered four-proposal checkpoint. Of 14 changed incumbents after four proposals, 10 lost and four gained held-out score. Across all assignments the mean fell from 929,051 to 926,326 ppm, with S1 up 155 and S2 down 5,605. Ten S1 finalists shared the same 12-component training score vector and mean 994,588, yet scored between 953,554 and 967,280 on holdout. In FunSearch S1 block 3, the final rule added terms such as `d*d*d*d//(10*r*r+u+1)` at step three. It reached 1,000,000 on training but dropped from proposal four's 959,855 to 954,861 on holdout. The comparison supports neither a universal four-step stopping rule nor a claim that exact training verification implies exact transfer. **Resolving evidence** would be a prospectively registered selection or stopping comparison with new training and sealed test data.

## What the packet authenticates

**High significance for method attribution.** The released seed, including its newline, hashes to the registered SHA-256 value. Neither the training seed nor the development seed was reused. All 60 boards differ even after ignoring row order. Both tasks use identical regressors. Rebuilding public selection before opening the seed produces exactly the published decision set. No hidden input appears in the supplied material inventories. There is no direct evidence of prior holdout access.

The 195 valid submissions comprise 173 distinct literal strings, with maxima of 153 characters and 121 syntax-tree nodes. All use `b` and `w`. Across 643 conditional comparisons, 459 use only `k` and 184 use only `k` and `n`. No explicit branch compares a board signature, though arithmetic tuning can still fit training data closely.

The common desk inputs, task strings, initial rule, method instruction hashes, X Factor verifier configurations and both engine inventory hashes match. Both X Factor variants have successful recorded starts and 76 total recorded submission calls across 12 assignments. In `ledger.py:36–50`, the controller supplies the strategy, claim and first research check. In `fun.py:61–108`, the adapter uses one aggregate fitness case, two islands, one sampler and one evaluator. The same investigator responds to the sampler over time. AutoResearch's HEAD log counts in opening order are 0, 15, 3, 10, 23 and 19. Counts of reflog changes alone cannot verify procedure. This is a constrained, controller-assisted expression comparison. It does not establish the quality of full autonomous research, independent solver development or distributed FunSearch.

I reconstructed all 103 prompt-free feedback payloads byte-for-byte. Of 227 events, the other 124 contain a nonempty prompt with only a digest and sizes in this packet. The engine histories, actual FunSearch imports, instruction-reading records, host settings and session isolation cannot be independently established from the packet. No independent evidence here establishes when the original seed was first inspected. The initial hashes and reproduced decisions constrain the results without proving chronology.

The console waits for the clock file to exist before printing materials in `ask.py:17–30`. The desk already contains `task.txt` and staged materials before the start signal in `bench.py:75–94,132–157`. If the desk was readable early, the print order alone cannot enforce the clock. Further, `bench.py:24–32,83–89` permits read-only inspection of supplied materials and supplies the assessor, while `question.txt` forbids reading evaluator files. This creates uncertainty about permissible access. The packet contains no demonstration that a participant exploited either ambiguity. **Resolving evidence** would include timestamped disclosure and holdout-access records, a single explicit materials rule, independently bound prompt bodies and histories, and verifiable session settings. Record method assignment separately from demonstrated compliance.

**High significance for the original replay validator.** The following negative controls changed only private in-memory copies of the published records. The pinned archive itself passed stronger checks. These experiments test what the replay can detect. They provide no evidence that the archive was altered.

| Controlled change | Published behavior | Observation that would resolve it |
|---|---|---|
| Give revised `63a9600f1873` the frozen engine file inventory | `replay.validate` accepts it. Recomputed decisions, trial rows and summaries are unchanged. | Reject an inventory whose normalized engine digest differs from `pins.json` for the scheduled arm. |
| Put that trial's first evaluation at 1,800 s while keeping its earlier reply | The same summaries pass. `replay.py:64–68` checks the lower bound on evaluation time. | Require every recorded evaluation to precede its own reply, preserving genuinely late replies. |
| Delete only the last proposal's `value` on frozen `40527490debb`, retaining its panel vector and timely reply | `outcome.py:64–75` treats it as interrupted. Recomputed selection changes from 937,799 to 963,463, moving frozen to 944,181 ppm and first place if decisions are regenerated. Existing `decisions.json` disagrees and the normal release comparison rejects this change. | Require explicit evidence of an unscored interruption consistent with the feedback and remaining events. Reject a missing value alongside completed scoring evidence. |

**Moderate significance for diversity.** `report.py:49–50` compares the entire ordered witness digest. Across all 48 panels, S1's 31 incumbent strings produced 20 distinct collections of ordered paths, 19 when row order is ignored, and 19 score vectors. The same counts for S2's 44 strings are 37, 31 and 30. AutoResearch and FunSearch on S2 block 1 both score 922,587 and choose the same unordered designs on all 48 boards, in different orders. Their `same_outcomes` count is zero. Revised and AutoResearch on S1 block 1 share their fallback exactly. **Resolving evidence** is already available from the witnesses. Report equality of text, order, design and score separately where diversity matters.

## Reproduction and checks

Run from the root of a full X-Factor Git checkout containing commit `d636f7851b6af462ba4334c1cc57bed27c27a70a`. A shallow clone may lack that commit. All inputs except the original validator are read from the checkout and checked against the frozen hashes. The script retrieves the original `replay.py` from that Git commit, verifies its SHA-256 value `2a72bc7a47a7000096e8e522147f47bba910c858ce6ddce53cb0a6dd45222cc5` and stages it in an automatically removed system temporary directory. The validator findings concern that version. No private review packet or running harness is needed.

```sh
python3 -IBS evaluation/policies/review/reproduce_policy.py
python3 -IBS evaluation/policies/review/reproduce_policy.py --exhaustive
```

The independent checker uses a data-only interpreter with lazy branches and direct sums of squared three-row minors. It enumerates each of 1,716 final choices on every board and loss setting, with 205,920 subsets and 2,779,920 deletion cases in total. It reconstructs all training scores and selects the earliest strict public maximum. It then validates each of the 75 incumbent witness digests covering 3,600 held-out traces, all trial fields, all task and combined arm summaries, and all pair tables. The output lists all ten paired difference vectors in S1 then S2 block order, every first crossing and all 37 overlaps in seconds. The exhaustive comparison matched all 3,194,880 prospective choices, including every feature and candidate tie order, against `priority.Panel` across the 60 boards and two loss settings. The programs encountered 7,912 tied maximum priorities across the replayed paths.

The validation controls import only the packet's policy modules and provide hashing primitives in place of the unavailable outer staging module. They exercise `replay.validate`, `outcome.public_choices`, `outcome.sample` and `report.aggregate` directly. They do not relaunch any harness. A synthetic public control `d+0//(r-9)` correctly fails training. Treating those same public panels as a simulated evaluation population gives a zero only on zero-based panel 7, yielding 719,282 and 624,495. A constant priority selects input order, and an unreachable division by zero remains unevaluated. Invalid grammar, excess size, oversized trees, signed floor division, remainder and integer-literal variants were also checked.

The independent replay ran under Python 3.14.7. The original pins specify 3.13.2. The final ordinary replay, including the historical Git validator and the controls, used 189.12 seconds wall time and 9.26 process CPU seconds. The separate exhaustive scoring check took 959.52 seconds wall time. These reviewer measurements are excluded from participant budgets.
