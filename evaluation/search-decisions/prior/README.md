# Public determinant comparators

Brent and Yedidia publish maximal sign and binary circulant representatives as integer words. At order 23 their sign word 72519 gives determinant magnitude **2,385,859,554,836,480**. A circulant is Toeplitz. Consecutive row and column windows from larger circulants, including simultaneous invertible index steps, can also give Toeplitz witnesses of order 23. [Tables 1–4 and encoding](https://arxiv.org/pdf/1801.00399) · [OEIS history of the sign-circulant value](https://oeis.org/A215723)

The following commands recompute the parent values for orders 23 through 53 and the exact determinants of the induced windows. The integer words and table values in `published.json` are transcribed from the cited tables. The scripts use integer arithmetic and the Python standard library.

```sh
python3 -B evaluation/search-decisions/prior/check.py
python3 -B evaluation/search-decisions/prior/decimations.py
```

All 62 published parent values agreed. Among 29,440 windows over the tested invertible steps, the strongest value came from the published order-23 circulant. The strongest strictly larger parent gave **1,587,962,487,767,040**. This checks a defined collection of public constructions. Other constructions, equivalences and previously computed unpublished results are possible. The [Toeplitz register](https://oeis.org/A215724) lists exact maxima through order 18.
