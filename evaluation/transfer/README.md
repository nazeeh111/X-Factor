# Recovering an earlier partial finding

A later failed attempt can hide useful evidence in a prior investigation. This controlled regression asks the live research packet to retrieve a scoped finding by its content, after the originating run ended with an unsuccessful induction. The two investigations have different objective wording. The prior checker accepts only the nine computed parity values for widths zero through eight.

| Same input and checks | Previous release (ea54955) | Current retrieval |
|---|---|---|
| Prior finite finding present in the new request | No | Yes, with its attempt number and historical scope |
| Failed final attempt remains recorded | Yes | Yes |
| New objective remains open and still requires live intake | Yes | Yes |

Run `python3 evaluation/transfer/replay.py` from the repository root. To compare releases, point `--engine` to the previous checkout's `xfactor.py`. This synthetic fixture exercises actual request and checker commands without model inference. A unit test also withdraws the original finding on recheck and verifies that it cannot reappear as a positive result. The experiment measures one retrieval failure and its repair. It does not measure discovery on unrelated frontier problems.
