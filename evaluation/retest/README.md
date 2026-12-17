# Which conclusions need another check?

One calibration change leaves the sharp response interval **[58, 68]** intact and changes the exact histogram count from **15,337 to 18,225**. The consequence for storage is **145,800 bytes** at eight bytes per histogram. The old count and derived storage claim stay visible as withdrawn and blocked, respectively. The new count and storage calculation are separate submissions.

The fixture uses the [interrupted spectroscopy problem](../discovery-and-transfer/transfer/packet/) and five parameter variants. A proposing [search](../discovery-and-transfer/transfer/private/reference.py) and a separately written [coefficient recursion](../discovery-and-transfer/transfer/private/independent.py) run locally. Ten checked conclusions include two derived statements. A registered group binds each panel to its own file. The other two groups check the intersection of two intervals and the storage requirement using exact earlier statements. The independent checker tests the relation between those statements and each submitted value.

## Results on the development fixture

Each workflow first does the same original investigation. Each then gets exactly one changed input. Three blocks rotate the order of the three workflows. Each of the nine runs finishes with the same ten current statements and the same [digest](score.py). The figures below are medians over three measurements each.

| Correction strategy | Checks | New proposals | Correction CPU s | Correction wall s | Whole run CPU s |
|---|---:|---:|---:|---:|---:|
| Retest affected claims | 5 | 2 | 2.24 | 14.75 | 7.88 |
| Retest every eligible claim | 11 | 2 | 3.19 | 14.37 | 8.33 |
| Rebuild in a new directory | 10 | 10 | 5.61 | 28.26 | 11.04 |

Selective retesting used less CPU in all three pairings against each alternative. Rechecking all eligible claims had a slightly lower median correction wall time. Host contention varied considerably. A fresh start includes recreating the panels and recomputing the proposals. All arms use the same solver code, supplied data and evidence rules. The driver counts verifier calls from the retest ledger plus explicitly submitted certificates. Rejected checks count. A blocked child costs no verifier call.

This measures reuse by deterministic programs on one dependency pattern. It cannot estimate gains in model reasoning, discovery probability, inference tokens or billed cost. One early development run failed because the storage check expected a fixed attempt number for the corrected premise. The replay now tests the actual statement supplied by the ledger. That development failure is outside the nine measurements.

## When one panel is unavailable

The [outage replay](outage.py) starts with two independently verified histogram counts and a storage estimate conditional on the first count. It removes the first calibration file and changes the second measurement. Retest reports attempt 1 as unavailable and blocks storage. It still checks attempt 2 and rejects the old count. Once the first panel returns with a different file digest, retest checks just attempts 1 and 3. The storage result keeps its condition, the second count stays unresolved and all three remaining research rounds are intact. The original submissions remain unchanged. This additional regression is separate from the timing measurements above.

## Replay from the repository root

```sh
python3 -B -S evaluation/retest/outage.py
python3 -B -S evaluation/retest/score.py
python3 -B -S evaluation/retest/compare.py --repeats 3 --output new-retests.jsonl
python3 -B -S evaluation/retest/score.py new-retests.jsonl
```

[Raw observations](measurements.jsonl) · [Checker](verify.py) · [Trace and correction commands](../../CLI.md#trace-a-claim-and-test-a-correction) · [Interruption, dispute and invalidation tests](../../tests/test_lineage.py)
