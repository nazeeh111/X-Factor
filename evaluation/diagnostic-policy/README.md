# Diagnosing a fault under a hard test budget

Seven possible faults produce different binary test outcomes. A researcher must find a policy that identifies the fault class, prove the policy optimal, and account for the hard limit on the cost of **every** path. This follow-up asked whether adaptive testing improves the result even when a fixed test order can meet the same cap. [Exact task](brief.md)

| Result on this task | Direct research | X Factor |
|---|---:|---:|
| Independently graded proof and computation | 10/10 | 10/10 |
| Researcher-reported elapsed time | ≈152 s | ≈208 s |
| User interventions | 0 | 0 |

Both reports proved the general recurrence and obtained an adaptive expected cost of **47/11** under the cap of 5. The best fixed order cost **5**. The independently reproduced saving was **8/11**. X Factor's executable checker reported a partial result because it certified the finite instance. The blind reader separately assessed the general proof. [Direct report](submission-2.md) · [X Factor report](submission-1.md) · [Criterion scores](grades.json)

## How the comparison ran

The evaluated engine was frozen before either solver received the task. A separate custodian wrote the brief, ten-point rubric and exact checker, then recorded their hashes. Two fresh instances of GPT-6.2-Sol at high effort each received the same brief, a seven-minute allowance, local Python and shell, and no network or collaborators. One used direct research and the other used the X Factor native workflow. The solvers worked in separate directories in a shared filesystem, with access boundaries enforced by instructions. During a schema search the X Factor researcher saw generic status-handling lines from an evaluation driver and reported no task-specific material. The custodian graded randomly relabeled, hashed reports before the assignments were revealed. This was one task and one sample per workflow. The elapsed figures came from the researchers. [Engine revision](https://github.com/nazeeh111/X-Factor/commit/c481d841549ac257c4bd07f375152943dea67d4c) · [Frozen commitments](commitment.json) · [Rubric](rubric.md) · [Assignment](assignment.json)

## Reproduce the numerical check

From this directory run `python3 replay.py`. It checks the frozen inputs and both submitted reports byte for byte, reruns the exact reference enumeration, checks the once-blind scores and prints the reproduced optima. The direct researcher's separate `python3 certificate.py` checks the disclosed trees and all 120 test orders. A new blind comparison requires a new private problem.
