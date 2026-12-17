# Independent test of the 219-edge candidate

This [second implementation](review/METHODS.md) asks whether a 220-edge prefix can exist in the binary 9-cube. It uses the earlier eight-dimensional forest bounds through order 112. It does not assume the 220 ceiling for two equal layers. The [original program](../cube219/README.md) and this investigator use different searches for the 111-vertex side and different tests of the attachments to the remaining 110 vertices. [Shared code](review/lineage.json) includes the earlier orbit and face routines. Neither calculation establishes the exact maximum or priority.

The [sealed checkpoint](review/proof.sha256) covers **5,787,082 of 6,182,936** masks in 101 complete intervals. It leaves 395,854 masks in 182 intervals. All eight labelled configurations printed by these completed searches fail the exact continuation test. Their contact check is only a necessary condition. No general exclusion follows from the snapshot alone.

## Reproduction

From the repository root, verify the source identities, interval controls, archived continuations and refusal to certify incomplete coverage. For a fresh run, the second command regenerates the entire catalogue, exercises independent controls and runs all 283 jobs without taking credit for any completed interval. Supply a new directory with at least 1 GiB free. Budget hours for the full check. Use Python 3.10 or later on a little-endian POSIX system and a C++17 compiler with unsigned 128-bit integers.

```sh
python3 -IBS evaluation/frontiers/prefix/replay.py
python3 -IBS evaluation/frontiers/prefix/replay.py --fresh /tmp/x-prefix-proof --jobs 4
```

The default is one worker. With more workers the job index modulo the worker count assigns each interval to exactly one process. The final independent validator checks coverage, digests, terminal counters and every labelled residual. It also compares stable results against all 101 previous jobs. An error or missing interval prevents the final receipt. The work directory holds inputs, attempt logs and counts, with CPU and elapsed time in `reproduction.json` on success. For interruption recovery, see [individual jobs and merging](review/README.md). Use `--fresh` for the run and verify steps when repeating the full computation.

The first source bundle was supplied before the reviewer finished a second native search. Files under `review` are its unmodified contents. The first attempt to call its inner runner with Python isolated mode failed to import a sibling module. The public wrapper invokes it with its documented interpreter flags. No solver ran during that failed import.
