# Ranking changes on public questions

The third catalogue has 56 positive questions, 77 references, eight groups and eight negatives. The second has 44 positives, 57 references, eleven groups and eight negatives. Empty counts correct abstentions. Cost per complete set includes all misses and negative checks. Each timing is a median of the forward and reverse reader blocks. The [protocol and limits](README.md) explain the ablations.

## Third catalogue

| Reader | First | Complete | Links | Groups | Empty | Unsafe | Bytes | CPU ms | Wall s | CPU ms / set |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| previous | 35 | 30 | 44 | 4 | 2 | 0 | 73,207 | 769.47 | 3.935 | 25.65 |
| lexical | 29 | 42 | 61 | 8 | 0 | 0 | 128,028 | 793.73 | 4.214 | 18.90 |
| revision | 53 | 53 | 73 | 8 | 2 | 0 | 101,582 | 777.92 | 4.126 | 14.68 |
| literal | 42 | 45 | 63 | 8 | 2 | 0 | 95,789 | 774.11 | 3.636 | 17.20 |
| equal_phrases | 52 | 51 | 71 | 8 | 2 | 0 | 102,896 | 805.75 | 4.209 | 15.80 |
| once | 53 | 44 | 61 | 7 | 2 | 0 | 82,331 | 836.54 | 4.484 | 19.01 |
| strict_note | 51 | 52 | 72 | 7 | 2 | 0 | 101,447 | 779.39 | 4.095 | 14.99 |
| strict_diagnostic | 48 | 48 | 68 | 8 | 2 | 0 | 99,692 | 789.44 | 4.118 | 16.45 |
| previous_intent | 51 | 51 | 71 | 8 | 2 | 0 | 101,480 | 799.10 | 3.784 | 15.67 |
| no_title_weight | 54 | 53 | 73 | 8 | 2 | 0 | 101,856 | 807.10 | 4.131 | 15.23 |

Revision against Previous. Each active question contributes once. The last column lists positive questions or negative controls that lost credit.

| Measure | Wins | Ties | Losses | Lost |
| --- | ---: | ---: | ---: | --- |
| first | 19 | 36 | 1 | fb7yiz9v2mt6 |
| complete | 23 | 33 | 0 | — |
| references | 24 | 32 | 0 | — |
| empty | 0 | 8 | 0 | — |

Setup used 48.98 child CPU and 202.70 elapsed seconds. Reader time excludes interpreter startup and shutdown.

## Second catalogue

| Reader | First | Complete | Links | Groups | Empty | Unsafe | Bytes | CPU ms | Wall s | CPU ms / set |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| previous | 37 | 35 | 47 | 8 | 8 | 0 | 63,420 | 613.28 | 3.362 | 17.52 |
| lexical | 30 | 32 | 42 | 8 | 0 | 0 | 102,207 | 570.21 | 2.742 | 17.82 |
| revision | 37 | 38 | 50 | 9 | 8 | 0 | 73,711 | 593.70 | 3.143 | 15.62 |
| literal | 37 | 38 | 50 | 9 | 8 | 0 | 73,287 | 576.03 | 3.014 | 15.16 |
| equal_phrases | 37 | 38 | 50 | 9 | 8 | 0 | 73,711 | 597.01 | 3.469 | 15.71 |
| once | 37 | 36 | 48 | 8 | 8 | 0 | 64,987 | 595.17 | 3.323 | 16.53 |
| strict_note | 37 | 38 | 50 | 9 | 8 | 0 | 72,861 | 597.65 | 3.268 | 15.73 |
| strict_diagnostic | 37 | 38 | 50 | 9 | 8 | 0 | 73,711 | 592.16 | 3.213 | 15.58 |
| previous_intent | 37 | 38 | 50 | 9 | 8 | 0 | 73,711 | 630.50 | 3.849 | 16.59 |
| no_title_weight | 36 | 36 | 48 | 9 | 8 | 0 | 72,327 | 609.47 | 3.431 | 16.93 |

Revision against Previous. Each active question contributes once. The last column lists positive questions or negative controls that lost credit.

| Measure | Wins | Ties | Losses | Lost |
| --- | ---: | ---: | ---: | --- |
| first | 0 | 44 | 0 | — |
| complete | 3 | 41 | 0 | — |
| references | 3 | 41 | 0 | — |
| empty | 0 | 8 | 0 | — |

Setup used 37.42 child CPU and 147.04 elapsed seconds. Reader time excludes interpreter startup and shutdown.
