# Blind publication transfer

**Incomplete and sealed.** At the 14 December 2026 recovery check, eight of the 36 registered slots had closing receipts. The eighth had opened before interruption. The original controller recovered it from its last durable observation, charged the full 900 seconds and admitted no further files. Slot nine was staged but unopened. The remaining 27 had no desk. No numerical grade, winner or cost per success is available.

A [new matched series](continuation.md) was specified before any results were opened. It retains every closed observation separately.

The [registered comparison](protocol.md) uses the original host’s GPT-6 setting with default reasoning. The resumed session has a different explicit effort setting and no verified match for the original execution profile. Keep the paused cohort separate from any new experiment. A later matched resumption must use the pinned versions and schedule, including all failed attempts. Do not start a replacement for an opened desk.

## Inspect a stopped campaign

From the repository root, use the controller store in its original location. Indices in the inventory are zero based.

```sh
python3 -B -S evaluation/paper-transfer/status.py --store PATH_TO_CONTROLLER_STORE
python3 -B -S evaluation/paper-transfer/status.py --test
```

The [inventory](status.py) checks the published instrument and counts controller paths without reading receipt contents, answers, inputs or keys. A closed path indicates a receipt exists. Its validity still requires an audit after closure. Inspect unexpected combinations of paths before using recovery. A staged path is eligible for the controller's inventory check, which can still reject a changed desk.

Only the [original controller](bench.py) may recover an interrupted slot. Its `--recover` mode requires the registered ID and store. An unopened desk that passes the inventory check waits for a participant, so arrange a matching investigator before running it. An opened desk can be closed only after the original deadline. Never open the results or hidden cases until all 36 observations have closed. Then apply the [anonymous technical review](review.md) before executing any submission.
