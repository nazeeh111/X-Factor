# Development on exposed banks

Exact includes the empty cases. The next three scores concern positive questions. All references counts questions where the packet contained every required record. Found and delivered count individual records. A note group must be complete on all related questions. Empty counts correct abstentions. Unsafe counts disclosures or unsupported records.

Each timing column is a median of totals over complete lookup blocks. Process time includes startup. Bytes use the normalized root and full request identifiers. Every lookup contributes cost. A dash means no finite observed cost per exact packet. Times exclude model inference.

Pairs give wins / ties / losses for the first named method against the second. Subject rows give exact / complete positive / correctly empty / unsafe. Their pairs compare the revision with the previous method.

## Confirmation

52 questions. 44 positive, 8 requiring abstention, 57 requested references. 11 note groups.

| Reader | Exact | Exact positive | All references | First | Empty | Found | Delivered | Note groups | Unsafe |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| previous | 17 | 9 | 38 | 37 | 8 | 50 | 112 | 9 | 0 |
| diagnostics | 17 | 9 | 38 | 37 | 8 | 50 | 112 | 9 | 0 |
| comparisons | 17 | 9 | 39 | 37 | 8 | 51 | 113 | 10 | 0 |
| settings | 19 | 11 | 39 | 38 | 8 | 51 | 108 | 10 | 0 |
| revision | 19 | 11 | 39 | 38 | 8 | 51 | 108 | 10 | 0 |
| lexical | 0 | 0 | 32 | 30 | 0 | 42 | 156 | 8 | 0 |

| Reader | Bytes | CPU ms | Wall ms | Process s | CPU ms / exact | Bytes / exact |
| --- | --- | --- | --- | --- | --- | --- |
| previous | 73,711 | 556.7 | 1541.8 | 2.023 | 32.75 | 4,335.9 |
| diagnostics | 73,711 | 583.2 | 1791.9 | 2.205 | 34.31 | 4,335.9 |
| comparisons | 74,495 | 582.3 | 1829.9 | 2.278 | 34.25 | 4,382.1 |
| settings | 70,475 | 591.5 | 1933.4 | 2.359 | 31.13 | 3,709.2 |
| revision | 70,203 | 583.1 | 1707.1 | 2.156 | 30.69 | 3,694.9 |
| lexical | 102,207 | 589.4 | 1931.8 | 2.484 | — | — |

| Reader | Against | Exact | Complete positive | Correctly empty |
| --- | --- | --- | --- | --- |
| diagnostics | previous | 0 / 52 / 0 | 0 / 44 / 0 | 0 / 8 / 0 |
| comparisons | previous | 0 / 52 / 0 | 1 / 43 / 0 | 0 / 8 / 0 |
| settings | previous | 2 / 50 / 0 | 1 / 43 / 0 | 0 / 8 / 0 |
| revision | previous | 2 / 50 / 0 | 1 / 43 / 0 | 0 / 8 / 0 |
| lexical | previous | 0 / 35 / 17 | 1 / 36 / 7 | 0 / 0 / 8 |
| comparisons | diagnostics | 0 / 52 / 0 | 1 / 43 / 0 | 0 / 8 / 0 |
| settings | diagnostics | 2 / 50 / 0 | 1 / 43 / 0 | 0 / 8 / 0 |
| revision | diagnostics | 2 / 50 / 0 | 1 / 43 / 0 | 0 / 8 / 0 |
| lexical | diagnostics | 0 / 35 / 17 | 1 / 36 / 7 | 0 / 0 / 8 |
| settings | comparisons | 2 / 50 / 0 | 0 / 44 / 0 | 0 / 8 / 0 |
| revision | comparisons | 2 / 50 / 0 | 0 / 44 / 0 | 0 / 8 / 0 |
| lexical | comparisons | 0 / 35 / 17 | 0 / 37 / 7 | 0 / 0 / 8 |
| revision | settings | 0 / 52 / 0 | 0 / 44 / 0 | 0 / 8 / 0 |
| lexical | settings | 0 / 33 / 19 | 0 / 37 / 7 | 0 / 0 / 8 |
| lexical | revision | 0 / 33 / 19 | 0 / 37 / 7 | 0 / 0 / 8 |

| Subject | Questions | Previous | Revision | Exact pairs |
| --- | --- | --- | --- | --- |
| hydrology | 13 | 4 / 8 / 2 / 0 | 5 / 8 / 2 / 0 | 1 / 12 / 0 |
| photometry | 13 | 4 / 10 / 2 / 0 | 4 / 11 / 2 / 0 | 0 / 13 / 0 |
| probability | 13 | 7 / 10 / 2 / 0 | 7 / 10 / 2 / 0 | 0 / 13 / 0 |
| quality | 13 | 2 / 10 / 2 / 0 | 3 / 10 / 2 / 0 | 1 / 12 / 0 |
| Without hydrology | 39 | 13 / 30 / 6 / 0 | 14 / 31 / 6 / 0 | 1 / 38 / 0 |
| Without photometry | 39 | 13 / 28 / 6 / 0 | 15 / 28 / 6 / 0 | 2 / 37 / 0 |
| Without probability | 39 | 10 / 28 / 6 / 0 | 12 / 29 / 6 / 0 | 2 / 37 / 0 |
| Without quality | 39 | 15 / 28 / 6 / 0 | 16 / 29 / 6 / 0 | 1 / 38 / 0 |

Exact sets lost to the previous reader — none.
Incomplete positive sets — `q17`, `q21`, `q23`, `q36`, `q48`.
False returns — none.

## Transfer

64 questions. 56 positive, 8 requiring abstention, 77 requested references. 8 note groups.

| Reader | Exact | Exact positive | All references | First | Empty | Found | Delivered | Note groups | Unsafe |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| previous | 13 | 11 | 53 | 53 | 2 | 73 | 156 | 8 | 0 |
| diagnostics | 12 | 10 | 53 | 53 | 2 | 73 | 157 | 8 | 0 |
| comparisons | 11 | 9 | 53 | 54 | 2 | 73 | 160 | 8 | 0 |
| settings | 24 | 21 | 53 | 54 | 3 | 73 | 124 | 8 | 0 |
| revision | 24 | 21 | 54 | 54 | 3 | 74 | 124 | 8 | 0 |
| lexical | 1 | 1 | 47 | 34 | 0 | 66 | 192 | 8 | 0 |

| Reader | Bytes | CPU ms | Wall ms | Process s | CPU ms / exact | Bytes / exact |
| --- | --- | --- | --- | --- | --- | --- |
| previous | 101,582 | 750.1 | 2876.9 | 3.284 | 57.70 | 7,814.0 |
| diagnostics | 102,278 | 760.5 | 2944.0 | 3.476 | 63.37 | 8,523.2 |
| comparisons | 104,415 | 746.8 | 2665.1 | 3.053 | 67.90 | 9,492.3 |
| settings | 81,738 | 834.9 | 3888.0 | 4.310 | 34.79 | 3,405.8 |
| revision | 81,564 | 790.7 | 2997.1 | 3.451 | 32.95 | 3,398.5 |
| lexical | 128,321 | 790.7 | 3483.9 | 4.060 | 790.73 | 128,321.0 |

| Reader | Against | Exact | Complete positive | Correctly empty |
| --- | --- | --- | --- | --- |
| diagnostics | previous | 0 / 63 / 1 | 0 / 56 / 0 | 0 / 8 / 0 |
| comparisons | previous | 0 / 62 / 2 | 1 / 54 / 1 | 0 / 8 / 0 |
| settings | previous | 13 / 49 / 2 | 1 / 54 / 1 | 1 / 7 / 0 |
| revision | previous | 13 / 49 / 2 | 1 / 55 / 0 | 1 / 7 / 0 |
| lexical | previous | 1 / 50 / 13 | 2 / 46 / 8 | 0 / 6 / 2 |
| comparisons | diagnostics | 0 / 63 / 1 | 1 / 54 / 1 | 0 / 8 / 0 |
| settings | diagnostics | 13 / 50 / 1 | 1 / 54 / 1 | 1 / 7 / 0 |
| revision | diagnostics | 13 / 50 / 1 | 1 / 55 / 0 | 1 / 7 / 0 |
| lexical | diagnostics | 1 / 51 / 12 | 2 / 46 / 8 | 0 / 6 / 2 |
| settings | comparisons | 13 / 51 / 0 | 0 / 56 / 0 | 1 / 7 / 0 |
| revision | comparisons | 13 / 51 / 0 | 1 / 55 / 0 | 1 / 7 / 0 |
| lexical | comparisons | 1 / 52 / 11 | 1 / 48 / 7 | 0 / 6 / 2 |
| revision | settings | 0 / 64 / 0 | 1 / 55 / 0 | 0 / 8 / 0 |
| lexical | settings | 1 / 39 / 24 | 1 / 48 / 7 | 0 / 5 / 3 |
| lexical | revision | 1 / 39 / 24 | 1 / 47 / 8 | 0 / 5 / 3 |

| Subject | Questions | Previous | Revision | Exact pairs |
| --- | --- | --- | --- | --- |
| engineering | 16 | 1 / 13 / 0 / 0 | 3 / 13 / 0 / 0 | 3 / 12 / 1 |
| mathematics | 16 | 6 / 12 / 1 / 0 | 9 / 13 / 1 / 0 | 3 / 13 / 0 |
| musicology | 16 | 5 / 14 / 1 / 0 | 5 / 14 / 1 / 0 | 1 / 14 / 1 |
| physics | 16 | 1 / 14 / 0 / 0 | 7 / 14 / 1 / 0 | 6 / 10 / 0 |
| Without engineering | 48 | 12 / 40 / 2 / 0 | 21 / 41 / 3 / 0 | 10 / 37 / 1 |
| Without mathematics | 48 | 7 / 41 / 1 / 0 | 15 / 41 / 2 / 0 | 10 / 36 / 2 |
| Without musicology | 48 | 8 / 39 / 1 / 0 | 19 / 40 / 2 / 0 | 12 / 35 / 1 |
| Without physics | 48 | 12 / 39 / 2 / 0 | 17 / 40 / 2 / 0 | 7 / 39 / 2 |

Exact sets lost to the previous reader — `xpixg42tkmfy`, `s4z4f0abpvny`.
Incomplete positive sets — `fb7yiz9v2mt6`, `v3ac946rmkbt`.
False returns — `yvli1v1027t8`, `wau8uwmbcsxz`, `ubm944bm7k6y`, `d8xllkzcit9w`, `adeps683phkf`.

## Continuity

100 questions. 75 positive, 25 requiring abstention, 110 requested references. 10 note groups.

| Reader | Exact | Exact positive | All references | First | Empty | Found | Delivered | Note groups | Unsafe |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| previous | 7 | 7 | 59 | 57 | 0 | 92 | 288 | 8 | 0 |
| diagnostics | 7 | 7 | 63 | 61 | 0 | 96 | 288 | 8 | 0 |
| comparisons | 11 | 11 | 67 | 61 | 0 | 100 | 288 | 8 | 0 |
| settings | 42 | 28 | 69 | 63 | 14 | 102 | 185 | 8 | 0 |
| revision | 44 | 30 | 71 | 64 | 14 | 105 | 185 | 8 | 0 |
| lexical | 0 | 0 | 40 | 32 | 0 | 61 | 300 | 5 | 0 |

| Reader | Bytes | CPU ms | Wall ms | Process s | CPU ms / exact | Bytes / exact |
| --- | --- | --- | --- | --- | --- | --- |
| previous | 177,910 | 1359.3 | 4526.4 | 4.978 | 194.19 | 25,415.7 |
| diagnostics | 178,119 | 1388.2 | 4979.6 | 5.363 | 198.31 | 25,445.6 |
| comparisons | 178,341 | 1368.4 | 4778.8 | 5.223 | 124.40 | 16,212.8 |
| settings | 115,042 | 1467.3 | 5459.8 | 5.967 | 34.94 | 2,739.1 |
| revision | 114,881 | 1410.2 | 4315.3 | 4.728 | 32.05 | 2,610.9 |
| lexical | 196,652 | 1378.1 | 4895.4 | 5.345 | — | — |

| Reader | Against | Exact | Complete positive | Correctly empty |
| --- | --- | --- | --- | --- |
| diagnostics | previous | 0 / 100 / 0 | 4 / 71 / 0 | 0 / 25 / 0 |
| comparisons | previous | 4 / 96 / 0 | 9 / 65 / 1 | 0 / 25 / 0 |
| settings | previous | 35 / 65 / 0 | 10 / 65 / 0 | 14 / 11 / 0 |
| revision | previous | 37 / 63 / 0 | 12 / 63 / 0 | 14 / 11 / 0 |
| lexical | previous | 0 / 93 / 7 | 2 / 52 / 21 | 0 / 25 / 0 |
| comparisons | diagnostics | 4 / 96 / 0 | 5 / 69 / 1 | 0 / 25 / 0 |
| settings | diagnostics | 35 / 65 / 0 | 6 / 69 / 0 | 14 / 11 / 0 |
| revision | diagnostics | 37 / 63 / 0 | 8 / 67 / 0 | 14 / 11 / 0 |
| lexical | diagnostics | 0 / 93 / 7 | 0 / 52 / 23 | 0 / 25 / 0 |
| settings | comparisons | 31 / 69 / 0 | 2 / 73 / 0 | 14 / 11 / 0 |
| revision | comparisons | 33 / 67 / 0 | 4 / 71 / 0 | 14 / 11 / 0 |
| lexical | comparisons | 0 / 89 / 11 | 0 / 48 / 27 | 0 / 25 / 0 |
| revision | settings | 2 / 98 / 0 | 2 / 73 / 0 | 0 / 25 / 0 |
| lexical | settings | 0 / 58 / 42 | 0 / 46 / 29 | 0 / 11 / 14 |
| lexical | revision | 0 / 56 / 44 | 0 / 44 / 31 | 0 / 11 / 14 |

| Subject | Questions | Previous | Revision | Exact pairs |
| --- | --- | --- | --- | --- |
| engineering | 20 | 2 / 13 / 0 / 0 | 10 / 15 / 4 / 0 | 8 / 12 / 0 |
| geography | 20 | 1 / 12 / 0 / 0 | 11 / 13 / 5 / 0 | 10 / 10 / 0 |
| linguistics | 20 | 2 / 11 / 0 / 0 | 10 / 15 / 3 / 0 | 8 / 12 / 0 |
| mathematics | 20 | 1 / 11 / 0 / 0 | 3 / 14 / 0 / 0 | 2 / 18 / 0 |
| physics | 20 | 1 / 12 / 0 / 0 | 10 / 14 / 2 / 0 | 9 / 11 / 0 |
| Without engineering | 80 | 5 / 46 / 0 / 0 | 34 / 56 / 10 / 0 | 29 / 51 / 0 |
| Without geography | 80 | 6 / 47 / 0 / 0 | 33 / 58 / 9 / 0 | 27 / 53 / 0 |
| Without linguistics | 80 | 5 / 48 / 0 / 0 | 34 / 56 / 11 / 0 | 29 / 51 / 0 |
| Without mathematics | 80 | 6 / 48 / 0 / 0 | 41 / 57 / 14 / 0 | 35 / 45 / 0 |
| Without physics | 80 | 6 / 47 / 0 / 0 | 34 / 57 / 12 / 0 | 28 / 52 / 0 |

Exact sets lost to the previous reader — none.
Incomplete positive sets — `ii1vlapn7bj7`, `lzfr830x7kw7`, `ka1d0vbsqft2`, `l5qb1s7qqz8o`.
False returns — `jba50cf8dbnn`, `lz4511h82u6z`, `gzmd2rk2tatm`, `qua3b5yqekzx`, `kuxonolmx75u`, `d7cjftakeikq`, `rdyd241kz7v7`, `hkpvgbfhwd0v`, `z1nnefgugcwh`, `prb1g8zso1bu`, `k26zx3a57xee`.

## Additional costs

Startup includes extraction of the pinned readers. Preparation includes version checks, creation and verification of the evidence ledgers. Checkout times cover a separate parity pass.

| Preparation | Child CPU s | Elapsed s |
| --- | --- | --- |
| Startup | 0.181 | 0.830 |
| confirmation | 35.586 | 68.312 |
| continuity | 65.352 | 184.237 |
| transfer | 45.590 | 106.465 |

| Checkout | Bytes | Lookup CPU ms | Process s |
| --- | --- | --- | --- |
| confirmation | 70203 | 563.25 | 1.824 |
| transfer | 81564 | 769.78 | 3.555 |
| continuity | 114881 | 1357.46 | 4.346 |

## Cost of rebuilding and repeating the development experiment

The second build gave identical packets. Preparation includes child process CPU. Lookups include all six readers, both orders and the additional checkout pass. Elapsed times sum the subprocess intervals within a replay. These records omit untimed scripting and the exploratory searches.

| Build | Setup CPU s | Setup wall s | Lookup CPU s | Process wall s |
| --- | --- | --- | --- | --- |
| First | 146.709 | 359.843 | 35.754 | 143.213 |
| Second | 143.985 | 307.364 | 35.513 | 123.619 |
