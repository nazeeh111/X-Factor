# Recovering an earlier partial finding

A later failed attempt can hide useful evidence in a prior investigation. This controlled regression asks the live research packet to retrieve a scoped finding by its content, after the originating run ended with an unsuccessful induction. The two investigations have different objective wording. The prior checker accepts only the nine computed parity values for widths zero through eight.

| Same input and checks | Previous release (ea54955) | Current retrieval |
|---|---|---|
| Prior finite finding present in the new request | No | Yes, with its attempt number and historical scope |
| Failed final attempt remains recorded | Yes | Yes |
| New objective remains open and still requires live intake | Yes | Yes |

Run `python3 evaluation/transfer/replay.py` from the repository root. To compare releases, point `--engine` to the previous checkout's `xfactor.py`. This synthetic fixture exercises actual request and checker commands without model inference. A unit test also withdraws the original finding on recheck and verifies that it cannot reappear as a positive result. The experiment measures one retrieval failure and its repair. It does not measure discovery on unrelated frontier problems.

## When a previous method loses support

A Pt100 calibration passed its ice-point tolerance under four-wire sensing. Correcting the input to two-wire sensing added 0.770 Ω of lead resistance. At 0.385 Ω/°C, the apparent temperature shifts by **2.00 °C**. A new investigator asking about lead resistance in a cryostat can now locate the withdrawn finding at its exact attempt and recheck.

Run the independent control from the repository root.

```sh
python3 evaluation/transfer/withdrawal.py --check
```

The replay changes the wiring back, tests producer and consumer opt-outs, and asks unrelated questions about archaeological lead. It checks that a verifier’s own digest cannot substitute for an input registered by the engine. To exercise existing state, add `--source-engine /path/to/older/xfactor.py`. The released `c8e2690` reader missed the valid warning. The new reader retrieves it while keeping the new investigation open and requiring its own source check. Retrieval uses shared words and can still miss synonyms or surface irrelevant matches.

## Recovering a construction with its exclusion

A shareable record of the order-23 Toeplitz investigation contains a matrix and a supplementary check of the Hamming ball around it. Given the continuation objective, the previous release returned the construction alone. A fresh packet now returns both, with the same source attempt and distinct claims. Changing the source to private removes both from that pending request. [Replay with the public scientific inputs](../search-decisions/continuation/transfer.py)

A failed certificate can also carry a useful result. In a separate control, the registered checker rejected a periodic seed at the parity-normalization step. A targeted follow-up recovered the checker’s observation despite a later, unrelated successful certificate. An unrelated genome question sharing the method wording received no such diagnostic. Rechecking a previously supported certificate can supersede its positive result. The diagnostic concerns that specific attempt, and the receiver must check its own problem. [Regression controls](../../tests/test_prior_findings.py)
