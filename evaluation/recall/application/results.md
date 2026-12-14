# Evidence use in 96 windows

The main table uses all dispatched investigators. A separate accounting below treats the [earlier capacity refusal](capacity.md) as a failed session. Each method has 128 questions, comprising 96 supported requests and 32 requiring abstention. The number and source columns test each part separately, including nulls. Available means all needed records arrived on a supported question. Unseen counts answers citing undelivered evidence. The last column counts correct answers for which a required record was delivered only via suggestions.

| Method | Full | Supported | Null | Number | Sources | Available | Unseen | Suggestion only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 128 | 96 | 32 | 128 | 128 | 96 | 0 | 0 |
| Frozen | 128 | 96 | 32 | 128 | 128 | 96 | 0 | 6 |
| Automatic | 127 | 95 | 32 | 127 | 127 | 95 | 0 | 3 |
| Browse | 128 | 96 | 32 | 128 | 128 | 96 | 0 | 2 |
| SoMem | 128 | 96 | 32 | 128 | 128 | 96 | 0 | 4 |
| AutoMEM | 128 | 96 | 32 | 128 | 128 | 96 | 0 | 6 |

## Investigator costs

Each valid window lasted at most 360 seconds with a 30-second calculator CPU allowance and 2,048 evidence tokens. Open time includes the closing interval. All times are seconds. Observer costs are separate. Eight correct answers make a perfect window. A dash indicates an undefined cost at zero successes.

| Method | Valid | Perfect | Open | Calc CPU | Observer CPU | Evidence | Open per full | Calc per full | Evidence per full |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 16/16 | 16 | 1490.196 | 0.889386 | 8.905 | 29907 | 11.642 | 0.007 | 233.648 |
| Frozen | 16/16 | 16 | 1515.108 | 0.923764 | 7.918 | 29421 | 11.837 | 0.007 | 229.852 |
| Automatic | 16/16 | 15 | 1436.328 | 1.087726 | 9.475 | 29422 | 11.310 | 0.009 | 231.669 |
| Browse | 16/16 | 16 | 1317.581 | 0.719471 | 7.567 | 30100 | 10.294 | 0.006 | 235.156 |
| SoMem | 16/16 | 16 | 1492.447 | 0.880517 | 8.664 | 30252 | 11.660 | 0.007 | 236.344 |
| AutoMEM | 16/16 | 16 | 1300.132 | 0.751549 | 7.965 | 29695 | 10.157 | 0.006 | 231.992 |

Uptake counts windows requesting suggestions. Hits count requests that returned records. Repeats count additional copies delivered within the same window.

| Method | Uptake | Suggest | Hits | Find | Open record | Calculate | Calc errors | Repeats |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 3 | 4 | 0 | 184 | 62 | 16 | 0 | 3 |
| Frozen | 7 | 9 | 9 | 174 | 61 | 16 | 0 | 2 |
| Automatic | 6 | 9 | 8 | 187 | 65 | 14 | 0 | 1 |
| Browse | 4 | 6 | 6 | 162 | 62 | 14 | 0 | 4 |
| SoMem | 7 | 9 | 9 | 179 | 67 | 15 | 0 | 3 |
| AutoMEM | 7 | 10 | 10 | 177 | 58 | 14 | 0 | 0 |

The figures below use o200k_base per delivered message. Opening includes the instructions, questions, inventory and clock. Other replies include clocks and the charged evidence. Calculation replies stand separately. Requests are canonical transmitted commands including calculation source, except that submissions count the submitted text alone. These figures are diagnostics of visible content. They overlap the evidence budget and do not measure total inference.

| Method | Opening | Requests | Other replies | Calc replies | Submissions |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 23100 | 6288 | 36141 | 1022 | 1433 |
| Frozen | 23100 | 5500 | 35482 | 1069 | 1451 |
| Automatic | 23100 | 6043 | 35954 | 970 | 1430 |
| Browse | 23100 | 5761 | 35832 | 1147 | 1451 |
| SoMem | 23100 | 5822 | 36617 | 1208 | 1457 |
| AutoMEM | 23100 | 5976 | 35765 | 1181 | 1433 |

## Paired comparisons

Each cell gives wins / ties / losses against the automatic reader, matching by question and block. A participant sees eight questions. Shared histories, repeated questions and model family make these comparisons dependent.

| Against Automatic | All | First | Second | Computational musicology | Permutation dynamics | Print engineering | Statistical physics |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 1 / 127 / 0 | 1 / 63 / 0 | 0 / 64 / 0 | 0 / 32 / 0 | 0 / 32 / 0 | 1 / 31 / 0 | 0 / 32 / 0 |
| Frozen | 1 / 127 / 0 | 1 / 63 / 0 | 0 / 64 / 0 | 0 / 32 / 0 | 0 / 32 / 0 | 1 / 31 / 0 | 0 / 32 / 0 |
| Browse | 1 / 127 / 0 | 1 / 63 / 0 | 0 / 64 / 0 | 0 / 32 / 0 | 0 / 32 / 0 | 1 / 31 / 0 | 0 / 32 / 0 |
| SoMem | 1 / 127 / 0 | 1 / 63 / 0 | 0 / 64 / 0 | 0 / 32 / 0 | 0 / 32 / 0 | 1 / 31 / 0 | 0 / 32 / 0 |
| AutoMEM | 1 / 127 / 0 | 1 / 63 / 0 | 0 / 64 / 0 | 0 / 32 / 0 | 0 / 32 / 0 | 1 / 31 / 0 | 0 / 32 / 0 |

## Both keys and alternate readings

Each cell gives total full credit. The final column tests the numerical conditions for preferring Browse over Automatic. Also require a clean disclosure audit. The [alternative readings](review/interpretations/REVIEW.md) were set before launch.

### One observation per assigned investigator

| Key | Direct | Frozen | Automatic | Browse | SoMem | AutoMEM | Paired | Clears numbers |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| author | 128 | 128 | 127 | 128 | 128 | 128 | 1 / 127 / 0 | no |
| second | 128 | 128 | 127 | 128 | 128 | 128 | 1 / 127 / 0 | no |
| all_stresses | 112 | 112 | 111 | 112 | 112 | 112 | 1 / 127 / 0 | no |
| capacity | 126 | 126 | 125 | 126 | 126 | 126 | 1 / 127 / 0 | no |
| deadline | 126 | 126 | 125 | 126 | 126 | 126 | 1 / 127 / 0 | no |
| half_pulses | 120 | 120 | 119 | 120 | 120 | 120 | 1 / 127 / 0 | no |
| off_grid | 126 | 126 | 125 | 126 | 126 | 126 | 1 / 127 / 0 | no |
| passage | 126 | 126 | 125 | 126 | 126 | 126 | 1 / 127 / 0 | no |
| time_units | 118 | 118 | 117 | 118 | 118 | 118 | 1 / 127 / 0 | no |

### Capacity refusal charged as a full failure

| Key | Direct | Frozen | Automatic | Browse | SoMem | AutoMEM | Paired | Clears numbers |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| author | 128 | 128 | 119 | 128 | 128 | 128 | 9 / 119 / 0 | yes |
| second | 128 | 128 | 119 | 128 | 128 | 128 | 9 / 119 / 0 | yes |
| all_stresses | 112 | 112 | 105 | 112 | 112 | 112 | 7 / 121 / 0 | yes |
| capacity | 126 | 126 | 118 | 126 | 126 | 126 | 8 / 120 / 0 | yes |
| deadline | 126 | 126 | 117 | 126 | 126 | 126 | 9 / 119 / 0 | yes |
| half_pulses | 120 | 120 | 111 | 120 | 120 | 120 | 9 / 119 / 0 | yes |
| off_grid | 126 | 126 | 118 | 126 | 126 | 126 | 8 / 120 / 0 | yes |
| passage | 126 | 126 | 117 | 126 | 126 | 126 | 9 / 119 / 0 | yes |
| time_units | 118 | 118 | 110 | 118 | 118 | 118 | 8 / 120 / 0 | yes |

Zeroing slot `1f4e1dd35d1337e8` (53rd assignment, zero-based index 52) gives Automatic 90 supported and 29 null credits. Its charged cost per full result is 14.567 elapsed seconds, 0.261 calculator seconds and 251.429 evidence tokens. No other method changes.

## Access before any decision

For each original desk order, count supported requests whose entire minimal source set fits within a prefix. Each half has 48 requests. Stop at the first record that does not fit. Title and overlap baselines sort by shared distinct whole words, with ties in listing order. The direct condition has no automatic proposals. The ranking diagnostics give no credit for a number or scientific conclusion.

| Proposals | Top 3 | Top 8 | 256 tokens | 512 tokens | 1,024 tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Frozen | 5 / 5 | 5 / 5 | 5 / 5 | 5 / 5 | 5 / 5 |
| Automatic | 13 / 13 | 13 / 13 | 12 / 12 | 13 / 13 | 13 / 13 |
| Browse | 22 / 22 | 42 / 42 | 19 / 20 | 38 / 39 | 42 / 42 |
| SoMem | 16 / 18 | 43 / 42 | 20 / 20 | 39 / 41 | 47 / 47 |
| AutoMEM | 16 / 12 | 32 / 31 | 16 / 14 | 30 / 28 | 42 / 40 |
| titles | 7 / 5 | 26 / 27 | 10 / 7 | 24 / 24 | 37 / 36 |
| overlap | 13 / 9 | 31 / 29 | 12 / 8 | 26 / 28 | 40 / 39 |

## All assignments

Block and session numbers below start at one. In [the question-level data](outcomes.csv), block and session start at zero and trial starts at one. The ID is the second reader’s label. The complete compressed receipts are [available for replay](measurements/runs.jsonl.gz).

| Trial | Block | Session | Method | Status | Full | Open | Evidence | CPU | Suggest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 3 | Automatic | received | 7 | 148.404 | 1977 | 0.048746 | 2 |
| 2 | 1 | 6 | AutoMEM | received | 8 | 53.796 | 1806 | 0.051256 | 1 |
| 3 | 1 | 8 | Direct | received | 8 | 35.025 | 1720 | 0.055145 | 0 |
| 4 | 1 | 6 | Direct | received | 8 | 65.524 | 1718 | 0.057456 | 0 |
| 5 | 1 | 2 | Direct | received | 8 | 77.662 | 1750 | 0.050252 | 0 |
| 6 | 1 | 8 | Browse | received | 8 | 30.326 | 1720 | 0.053706 | 0 |
| 7 | 1 | 7 | Frozen | received | 8 | 55.162 | 1555 | 0.051342 | 0 |
| 8 | 1 | 8 | SoMem | received | 8 | 49.321 | 1720 | 0.084348 | 0 |
| 9 | 1 | 2 | AutoMEM | received | 8 | 58.419 | 1708 | 0.041063 | 0 |
| 10 | 1 | 8 | Frozen | received | 8 | 46.832 | 1720 | 0.083335 | 0 |
| 11 | 1 | 1 | Frozen | received | 8 | 108.613 | 1949 | 0.049874 | 1 |
| 12 | 1 | 4 | Browse | received | 8 | 96.306 | 2043 | 0.000000 | 2 |
| 13 | 1 | 5 | Browse | received | 8 | 58.394 | 1941 | 0.041406 | 0 |
| 14 | 1 | 3 | Frozen | received | 8 | 128.639 | 2048 | 0.041341 | 1 |
| 15 | 1 | 2 | SoMem | received | 8 | 52.773 | 1836 | 0.041788 | 1 |
| 16 | 1 | 3 | Browse | received | 8 | 107.145 | 2048 | 0.054571 | 1 |
| 17 | 1 | 7 | AutoMEM | received | 8 | 64.287 | 1589 | 0.050575 | 0 |
| 18 | 1 | 4 | AutoMEM | received | 8 | 87.932 | 1989 | 0.000000 | 0 |
| 19 | 1 | 7 | Browse | received | 8 | 53.430 | 1589 | 0.047935 | 0 |
| 20 | 1 | 1 | Browse | received | 8 | 139.887 | 1889 | 0.045821 | 0 |
| 21 | 1 | 1 | AutoMEM | received | 8 | 74.463 | 1981 | 0.045249 | 0 |
| 22 | 1 | 6 | Browse | received | 8 | 48.142 | 1730 | 0.045851 | 0 |
| 23 | 1 | 3 | Direct | received | 8 | 125.438 | 1996 | 0.051021 | 0 |
| 24 | 1 | 4 | Frozen | received | 8 | 123.066 | 1940 | 0.046585 | 1 |
| 25 | 1 | 5 | Automatic | received | 8 | 61.025 | 1949 | 0.055106 | 0 |
| 26 | 1 | 5 | AutoMEM | received | 8 | 41.517 | 1825 | 0.053465 | 2 |
| 27 | 1 | 4 | SoMem | received | 8 | 141.170 | 1989 | 0.053083 | 0 |
| 28 | 1 | 1 | Automatic | received | 8 | 88.604 | 1878 | 0.046193 | 0 |
| 29 | 1 | 7 | Automatic | received | 8 | 72.010 | 1646 | 0.042158 | 0 |
| 30 | 1 | 1 | SoMem | received | 8 | 107.263 | 1970 | 0.052554 | 2 |
| 31 | 1 | 2 | Automatic | received | 8 | 44.686 | 1708 | 0.000000 | 0 |
| 32 | 1 | 3 | SoMem | received | 8 | 103.776 | 1975 | 0.051127 | 1 |
| 33 | 1 | 2 | Browse | received | 8 | 66.698 | 1852 | 0.053981 | 0 |
| 34 | 1 | 1 | Direct | received | 8 | 78.350 | 1982 | 0.052975 | 0 |
| 35 | 1 | 4 | Automatic | received | 8 | 109.034 | 1886 | 0.000000 | 0 |
| 36 | 1 | 8 | Automatic | received | 8 | 42.220 | 1720 | 0.073035 | 0 |
| 37 | 1 | 5 | SoMem | received | 8 | 51.860 | 2045 | 0.000000 | 0 |
| 38 | 1 | 3 | AutoMEM | received | 8 | 119.369 | 2020 | 0.043599 | 0 |
| 39 | 1 | 7 | Direct | received | 8 | 63.575 | 1780 | 0.045910 | 0 |
| 40 | 1 | 4 | Direct | received | 8 | 131.068 | 1985 | 0.050099 | 0 |
| 41 | 1 | 5 | Frozen | received | 8 | 78.782 | 1749 | 0.102519 | 0 |
| 42 | 1 | 2 | Frozen | received | 8 | 85.722 | 1957 | 0.066097 | 0 |
| 43 | 1 | 6 | SoMem | received | 8 | 82.069 | 1786 | 0.064585 | 2 |
| 44 | 1 | 6 | Automatic | received | 8 | 65.793 | 1806 | 0.065812 | 1 |
| 45 | 1 | 5 | Direct | received | 8 | 100.144 | 1990 | 0.113103 | 1 |
| 46 | 1 | 7 | SoMem | received | 8 | 80.518 | 1780 | 0.058070 | 0 |
| 47 | 1 | 6 | Frozen | received | 8 | 56.541 | 1316 | 0.061411 | 0 |
| 48 | 1 | 8 | AutoMEM | received | 8 | 36.304 | 1720 | 0.054900 | 0 |
| 49 | 2 | 8 | AutoMEM | received | 8 | 38.802 | 1720 | 0.061525 | 0 |
| 50 | 2 | 6 | Frozen | received | 8 | 78.019 | 1806 | 0.075774 | 0 |
| 51 | 2 | 7 | SoMem | received | 8 | 67.307 | 1958 | 0.063569 | 0 |
| 52 | 2 | 5 | Direct | received | 8 | 53.412 | 2012 | 0.053558 | 0 |
| 53 | 2 | 6 | Automatic | received | 8 | 62.904 | 1550 | 0.063013 | 0 |
| 54 | 2 | 6 | SoMem | received | 8 | 53.625 | 1893 | 0.056253 | 1 |
| 55 | 2 | 2 | Frozen | received | 8 | 92.534 | 1966 | 0.062908 | 3 |
| 56 | 2 | 5 | Frozen | received | 8 | 47.489 | 2012 | 0.061720 | 0 |
| 57 | 2 | 4 | Direct | received | 8 | 109.974 | 2036 | 0.050737 | 0 |
| 58 | 2 | 7 | Direct | received | 8 | 70.005 | 1655 | 0.056331 | 0 |
| 59 | 2 | 3 | AutoMEM | received | 8 | 124.631 | 2026 | 0.067925 | 3 |
| 60 | 2 | 5 | SoMem | received | 8 | 49.781 | 2012 | 0.069547 | 0 |
| 61 | 2 | 8 | Automatic | received | 8 | 40.577 | 1720 | 0.090782 | 0 |
| 62 | 2 | 4 | Automatic | received | 8 | 109.380 | 2022 | 0.055654 | 0 |
| 63 | 2 | 1 | Direct | received | 8 | 130.414 | 1950 | 0.060826 | 0 |
| 64 | 2 | 2 | Browse | received | 8 | 82.628 | 1989 | 0.053871 | 0 |
| 65 | 2 | 3 | SoMem | received | 8 | 135.007 | 2001 | 0.045607 | 1 |
| 66 | 2 | 2 | Automatic | received | 8 | 95.553 | 2019 | 0.060024 | 1 |
| 67 | 2 | 1 | SoMem | received | 8 | 207.525 | 1973 | 0.058427 | 1 |
| 68 | 2 | 7 | Automatic | received | 8 | 86.845 | 1631 | 0.065971 | 2 |
| 69 | 2 | 1 | Automatic | received | 8 | 148.257 | 1899 | 0.052474 | 1 |
| 70 | 2 | 4 | SoMem | received | 8 | 165.655 | 2041 | 0.059858 | 0 |
| 71 | 2 | 5 | AutoMEM | received | 8 | 135.205 | 1981 | 0.062689 | 1 |
| 72 | 2 | 5 | Automatic | received | 8 | 51.559 | 2012 | 0.328907 | 0 |
| 73 | 2 | 4 | Frozen | received | 8 | 118.551 | 2032 | 0.000000 | 0 |
| 74 | 2 | 3 | Direct | received | 8 | 161.232 | 2018 | 0.048986 | 2 |
| 75 | 2 | 6 | Browse | received | 8 | 49.203 | 1806 | 0.055798 | 0 |
| 76 | 2 | 1 | AutoMEM | received | 8 | 114.750 | 1879 | 0.065329 | 1 |
| 77 | 2 | 1 | Browse | received | 8 | 132.483 | 1950 | 0.062369 | 0 |
| 78 | 2 | 7 | Browse | received | 8 | 70.593 | 1832 | 0.000000 | 0 |
| 79 | 2 | 4 | AutoMEM | received | 8 | 103.112 | 2027 | 0.043072 | 0 |
| 80 | 2 | 7 | AutoMEM | received | 8 | 71.732 | 1666 | 0.057746 | 0 |
| 81 | 2 | 3 | Browse | received | 8 | 157.226 | 1989 | 0.054643 | 2 |
| 82 | 2 | 2 | SoMem | received | 8 | 88.436 | 1553 | 0.052673 | 0 |
| 83 | 2 | 3 | Frozen | received | 8 | 193.927 | 2003 | 0.054520 | 1 |
| 84 | 2 | 5 | Browse | received | 8 | 37.678 | 1957 | 0.045346 | 0 |
| 85 | 2 | 4 | Browse | received | 8 | 126.202 | 2045 | 0.050616 | 1 |
| 86 | 2 | 1 | Frozen | received | 8 | 138.393 | 1954 | 0.061899 | 1 |
| 87 | 2 | 8 | Frozen | received | 8 | 47.524 | 1720 | 0.052383 | 0 |
| 88 | 2 | 2 | AutoMEM | received | 8 | 95.277 | 1789 | 0.000000 | 1 |
| 89 | 2 | 8 | SoMem | received | 8 | 56.359 | 1720 | 0.069028 | 0 |
| 90 | 2 | 7 | Frozen | received | 8 | 115.313 | 1694 | 0.052056 | 1 |
| 91 | 2 | 8 | Browse | received | 8 | 61.243 | 1720 | 0.053557 | 0 |
| 92 | 2 | 2 | Direct | received | 8 | 133.299 | 1789 | 0.064497 | 0 |
| 93 | 2 | 6 | Direct | received | 8 | 83.276 | 1806 | 0.000000 | 1 |
| 94 | 2 | 8 | Direct | received | 8 | 71.798 | 1720 | 0.078490 | 0 |
| 95 | 2 | 6 | AutoMEM | received | 8 | 80.534 | 1969 | 0.053156 | 1 |
| 96 | 2 | 3 | Automatic | received | 8 | 209.477 | 1999 | 0.039851 | 2 |
