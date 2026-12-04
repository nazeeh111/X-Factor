# Held-out construction trial for A(22,10,8)

Both workflows submitted the published **25-word code**. Neither improved the lower bound. Their submissions were byte-identical. The problem remains open with bounds **25–33**. [Brouwer's current table](https://aeb.win.tue.nl/codes/Andw.html#d10) · [Rosin's construction paper](https://arxiv.org/html/2603.00174v1#S2)

| Workflow | Best verified size | First witness observed after gate |
| --- | ---: | ---: |
| Direct research | 25 | 2.730 s |
| X Factor native | 25 | 12.740 s |

The timestamps measure when each participant deposited an already supplied construction. X Factor independently checked it in the native loop at 21.657 s and checked its final submission at 175.618 s. Both checks matched the sealed witness and registered file digests. The timer ran from 22:41:18 to 22:44:18 UTC on December 4, 2026.

## Method and limits

Two fresh agents with the same inherited model and effort ran concurrently on one machine. Both received the same checked incumbent, exact public checker and offline source notes, including Rosin's description of bit-swap tabu search. Both could use the local shell, Python and C++ compiler. The X Factor arm additionally used its frozen native CLI at `f1f8e86`, with learning off. The later comparison change at `79763dc` is outside this evaluation.

The direct arm used bit-swap tabu, completed incumbent exchanges of up to eight words, and tested a specific cyclic symmetry. The X Factor arm used bit-swap tabu, completed incumbent exchanges of up to seven words, and tested orbit packings for specified prime-order actions. These search descriptions record what each participant reported. The exact referee independently checked submitted codes.

Both arms had the same wall-clock limit and were assigned one compute job at a time. The X Factor participant reported that its orbit search briefly overlapped the tabu process during shutdown. CPU-time equality was not verified. This single trial records an equal score on one problem with a compute-protocol deviation.

## Independent bound checks

The published lower-bound witness has 25 distinct 22-bit words, each with eight ones. The referee verified that no two supports share a four-element subset. A separate XOR check confirmed all 300 pairwise distances and a minimum distance of 10. [Published witness](https://aeb.win.tue.nl/codes/cwc/d10/a22.10.8.25)

For length 21, center each weight-8 indicator by subtracting $8/21$ in every coordinate. The centered vectors lie in a 20-dimensional subspace, and distinct vectors have inner product at most $3-64/21=-1/21$. Any nonzero affine dependence would give two equal positive combinations of disjoint groups of these vectors. The inner product of the two combinations would be strictly negative, contradicting the squared norm of their common value. Thus a feasible length-21 code has at most 21 words. For each of the 22 coordinates of a length-22 code, retain the words with a zero there and shorten them to length 21. Since each original word contributes to 14 such shortenings, $14M\le22\cdot21$, so $M\le33$. This reproduces the published bound using the argument underlying Agrell, Vardy and Zeger Corollary 5 (26) and the zero-coordinate Johnson recurrence in Theorem 9. [Primary paper](https://publications.lib.chalmers.se/records/fulltext/local_14986.pdf) · [Agrell's table](https://codes.se/bounds/cw.html)

## Replay

```sh
python3 -B evaluation/discovery-and-transfer/constant-weight/replay.py
```

The replay verifies the prelaunch commitment, participant inputs, both sealed observations, baseline and final native checks, and the exact scorer's valid and invalid controls. The [frozen archive](frozen.zip) contains the protocol, scorer, observer, source notes, starting code and sealed witnesses. The [trial receipt](trial.json) records the observer timestamps and native check history.
