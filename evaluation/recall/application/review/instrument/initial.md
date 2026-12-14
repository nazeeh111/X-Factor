# Application instrument pretrial review

**Hold launch and freeze again after the delivery fix.** The assigned Elephant–Goldfish review verified at `13223384d60f97939a854c1fb4d07b914cf6dffa9464de2a5dcecdcfae1d7410`. The hashes in [reviewed.sha256](reviewed.sha256) identify the original instrument. I used the exposed confirmation fixture and synthetic answers only. I did not inspect any application case, key, live trial or outside engine.

## Findings

1. **An interrupted command can earn supported credit.** In [check_delivery.py](check_delivery.py) I closed the output consumer on a real `open R01`. The client exited 120 with BrokenPipe, and the consumer read zero bytes. A subsequent submission succeeded. Replay counted R01 as delivered, charged 512 artificial fixture tokens and awarded full credit for a synthetic Q1 answer citing R01. The observer marks delivery when publishing the reply (`observe.py` lines 129–142), before the client checks and writes it (`ask.py` lines 30–37). Replay trusts that timestamp (`score.py` lines 103–107). Record a client acknowledgment after checked output and successful flush. Keep spent cost for interrupted and late commands. Exclude unacknowledged evidence from support or fail the session. Test broken pipes, missing acknowledgments, final receipt failure and the exact deadline. A flush establishes the client boundary only. Host truncation and actual model attention remain unobserved.
2. **Local command failures are invisible.** A calculation with 8,179 UTF-8 source bytes exited 1 and left no observer event. The transport adds JSON syntax and escapes before enforcing 8,192 bytes (`ask.py` lines 14–18). Account for locally rejected attempts without executing them. State which byte count applies. Preserve the finality of the first submission attempt.
3. **Validate token counts independently before staging.** [check_scoring.py](check_scoring.py) changed each fixture price to one token without changing its text digest. `supply.check_prices` passed and a record was supplied for one token. The existing `tokens.py --check` recomputes the counts. Retain that check against the same inputs as the freeze and verify the frozen slot digests at replay. This is a dependency of the measurement. I found no evidence of a wrong price in the actual bank.

## Other checks

The stock controls passed, including assignment balance, reversal, repeat charging, command failure, malformed numbers and receipt changes. An independent truth table matched full credit in 17,296 combinations of targets, answers and deliveries. A final delivery one nanosecond before the deadline qualified. At and after the deadline it expired. Evidence sent exactly at the deadline retained its full 1,024-token fixture charge with no eligible sources.

The protocol's all-null baseline is 32/128, with zero supported answers. Report supported accuracy independently. In addition to the disclosed note cue, grouped titles retain positions within each run in one direction or the other (`supply.py` lines 68–76, `desk.py` lines 21–29). Compare fixed within-title positions in both orders as a source-availability diagnostic. Whether position predicts answers in the sealed bank remains untested. I found no additional score shortcut or direct private field in the reviewed rendering path. Isolation is cooperative.

## Reproduce on the reviewed snapshot

From the X-Factor root, run the following. The delivery test deliberately reproduces the old failure and may stop at the receipt assertion once fixed.

```sh
python3 -IBS evaluation/recall/application/controls.py
python3 -IBS evaluation/recall/application/review/instrument/check_delivery.py
python3 -IBS evaluation/recall/application/review/instrument/check_scoring.py
```
