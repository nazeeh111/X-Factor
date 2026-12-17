# Similar settings broke automatic evidence selection

Asked about the green comb under a half-wave plate, the revised reader led with a measurement on the **red** comb. Asked for a west Bridge cadence, it returned a result about the refrain. Both statements matched their historical records. Neither supported the requested conclusion.

The [frozen revision](https://github.com/nazeeh111/X-Factor/tree/365272c) returned **4 exact sets in 120 questions** against 1 for its predecessor. It met the [registered relative criterion](protocol.md). Every gain came from engineering. On questions requiring silence it returned unrelated leads 29 times out of 30. It got only one of fifteen groups with different return notes completely right.

| Reader | Complete /90 | Exact positives /90 | Correctly empty /30 | References found /160 | Delivered records | Delivered bytes | CPU ms per exact set |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous | 29 | 1 | 0 | 73 | 312 | 192,952 | 2,096.86 |
| BM25 | 30 | 1 | 0 | 73 | 360 | 218,581 | 2,058.19 |
| Comparisons | 29 | 1 | 0 | 76 | 313 | 193,070 | 2,102.16 |
| Revision | 29 | 3 | 1 | 75 | 293 | 180,847 | 535.48 |

The revision gained three exact sets and lost none against the previous reader. It gained no complete positive sets. BM25 recovered all targets on nine positives missed by the revision and lost eight others. No private, superseded or falsely authoritative record appeared. None of the four readers got any of the 17 questions with a revised target exactly right. [All scores and costs](results.md) · [Alternative readings and reassessments](alternatives.md)

This is a test of finding evidence. The 216 earlier [development questions](../selection/README.md) were much easier for this reader. These new failures are now public regression cases.

## Custody, ambiguity and shortcuts

The [protocol and engine pins](https://github.com/nazeeh111/X-Factor/commit/195a074) preceded the author. We committed the [manifest](https://github.com/nazeeh111/X-Factor/commit/fb60392) before opening the [cases](cases/README.md), then the [second key](https://github.com/nazeeh111/X-Factor/commit/c333a25) before showing the reviewer the answers. Both fresh agents could share a model family. Neither wrote the search code. The author took about 18 minutes and the reviewer about 13. Neither human supervision time nor provider cost is metered.

The [reviewer](review/audit-report.md) agreed on all 120 sets and independently checked 121 input versions. During the second stage a wildcard also hashed one out-of-packet file. Only its digest was displayed, after both keys were sealed. Two empty answers admit [other readings](sensitivity.md). Under one, a bijection already transfers the count 200. Neither changes the exact-set conclusion. A separate optical example requires distinguishing the observed net ratio of 168/13 from the result 173/13 at fixed amplitudes.

Question identifiers correlate with answer size. They never enter the ordinary query. A [separate control](separation.md) also removed them from the writer and stripped the five private histories and fifteen private verifier entries. All **480 normalized packets** matched again. This leaves possible wording cues. The grader checks the exact current statement, status, conditions and locator. Sixty altered packets failed to earn credit even though they retained the attempt number.

Use only the registered JSON format. The writer always supplies booleans for revisions. Calling the example oracle directly with a string such as `"false"` can select the revised branch. The code and keys remain as frozen.

## Replay and cost

Use a full Git checkout and Python 3.10 or newer on a POSIX system. Supply a new output directory. The live check requires identical behavior, so use the historical checkout to reproduce the original after later changes.

```sh
S=evaluation/recall
(cd "$S" && shasum -a 256 -c continuation/pins.sha256)
(cd "$S/continuation" && shasum -a 256 -c commitment.sha256 reader.sha256)
python3 -IBS "$S/continuation/review/audit.py"
python3 -IBS "$S/continuation/sensitivity.py" --check
python3 -IBS "$S/selection/trial.py" /tmp/xf-fifth --fresh --check-live
python3 -IBS "$S/selection/report.py" --fresh --check --repeat /tmp/xf-fifth
python3 -IBS "$S/continuation/separation.py"
```

Both [full builds](measurements/) gave identical packets across four rotated blocks and a separate checkout pass. The first is primary. Startup plus preparation took 88.269 and 86.614 child CPU seconds. Lookups cost 35.789 and 37.731 CPU seconds including misses, with 75.323 and 102.585 seconds summed process time. The revision used 2.1% and 6.1% more lookup CPU than the predecessor but sent 6.3% fewer bytes. Ratios per exact result are unstable with so few hits. The [separation control](measurements/separation.txt) added 87.942 child CPU seconds and 125.944 elapsed. Lookup made no model calls. Repetition tests reproducibility on the same examples.
