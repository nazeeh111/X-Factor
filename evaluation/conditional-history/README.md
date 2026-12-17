# Recovering a conditional result across tariff changes

A winter bridge crossing costs 7 at the standard tariff and 2 with a voucher. Revision `21c4036` described the standard result as worse than the voucher result. Both checker receipts recorded a conditional finding. Only their prose explained which permit applied. The revised native packet preserves both measurements and abstains from comparing them. For conditional metrics, a comparison requires matching explicit assumptions and matching checker detail. Changes in wording can therefore split groups even when a human would interpret the conditions as equivalent.

The trial submits five feasible route certificates and 96 closed routes. Each submission invokes the independent checker, commits the result, and returns a new native packet. Separate processes reopen the investigation. After the closed routes bury the feasible witnesses, the operator disputes the fifth attempt. Two changes to the registered tariff file and an intervening recheck produce three distinct assessments of the fourth attempt.

| Native observation | Released runtime | Revised runtime |
| --- | --- | --- |
| Rank 2 under a voucher against 7 without one | Standard route labeled worse | Abstains |
| Distinct explicit permit types retained at attempt 101 | 0 | 3 |
| Suggested witness after the operator correction and first tariff change | Disputed attempt 5 | Undisputed attempt 4 |
| Recheck of the bonded ferry under the spring tariff | 9 | 9 |
| Search for the recorded bonded spring premises | No hits | Attempt 4 |
| Exact attempt read after the summer change | Unresolved, both earlier premise sets omitted | Winter original, spring recheck, currently unresolved |
| Fresh investigation retrieving a prose-only conditional result | Historical status and conclusion | Historical status, conclusion and original qualifying detail |

A separate direct calculation enumerates the recorded routes and computes their cost from the new edge prices and permit rebates. It finds a spring toll of 9 for the bonded ferry. Both runtimes reproduce this value when explicitly directed to the fourth witness. The difference concerns selection and the evidence available to the next investigator. The receiver treats every transferred result as historical and omits the disputed submission.

**Follow-up after the recall changes.** The previous experiment retrieved prose from an earlier tariff even when the underlying inputs had changed. The original table and recorded run above describe that earlier version. The current replay keeps the same after-drift observation in `peer_transfer`. It requires an empty automatic transfer while local evidence is stale. The original ledger still exposes the earlier terms on explicit inspection. Rechecking attempts 1, 2, 4 and 5 against summer prices must restore both prose-qualified results and the new summer premise on attempt 4 to a fresh investigation. The disputed voucher stays excluded even after a successful recheck. The added stage is outside the timing sample.

## Reproduce

Run `python3 evaluation/conditional-history/replay.py` from the repository root. The script extracts the fixed baseline with `git archive`, creates older-format native checkpoints with it, and exercises both readers using `research --native`, `research --resume`, `xfactor.py submit --next`, and `xfactor.py recheck`. The direct calculation reads source history and uses a separate cost implementation. The final assertions cover comparison, retention, operator corrections, search, recheck, disclosure, and cross-investigation transfer. For a separate released checkout, pass `--baseline-root PATH`. The public baseline is `42bd2ce476f36f247bdcaf838967089a76c786eb`. This local trial used `21c4036`. For a source archive or shallow checkout, use `python3 evaluation/conditional-history/replay.py --candidate-only --rounds 12` to run the independent arithmetic and adverse controls without Git history. Pass `--output PATH` to save the machine-readable results. [Recorded run](results.json)

At 101 attempts the revised compact JSON packet was 6,434 bytes, versus 5,666 for the baseline and 53,143 for full disclosure of the revised run's history. At five attempts the revised packet was 4,724 bytes and full history was 3,702. The framework's fixed request overhead matters on short histories. Median warmed native resume times over five fresh processes were 67.36 ms revised and 63.28 ms baseline at 101 attempts. These timings include process launch, file reads and packet construction. They provide a local cost observation, with too few samples for a speed claim.

This deterministic engineering replay measures loss and recovery of historical evidence. Its 96 intervening submissions are unsuccessful paths from one small network. A multi-day investigator facing a genuinely unfamiliar problem may choose very different experiments. No language model or human selected the route certificates in this replay.
