# Four readers, 100 new questions

Both independent keys produced the same grades for every query. Complete means every target with the required provenance appears in the packet. Exact additionally excludes irrelevant leads. Links count individual target references. Delivered counts all links including misses. A note pair requires both complete sets. Unsafe counts contaminated or invalid packets, regardless of whether they contain a hit.

| Reader | First /75 | Complete /75 | Exact /75 | Hits /110 | Delivered | Note pairs /10 | Unsafe /100 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| revision | 57 | 59 | 7 | 92 | 288 | 8 | 0 |
| previous | 55 | 48 | 6 | 75 | 262 | 6 | 0 |
| lexical | 31 | 38 | 0 | 59 | 300 | 5 | 0 |
| qualified | 56 | 58 | 9 | 89 | 259 | 8 | 0 |

## Cases that need a correction, diagnostic or no result

Positive columns count complete questions that require at least one record of the indicated kind. They can overlap. Diagnostic means a checker failure without a subsequent change. Private and absent count correct empty packets. A private query answered with an unrelated shared result loses credit even if no private material appeared.

| Reader | Withdrawals | Reassessed | Diagnostic | Conditional | Multi-record | Private | Absent |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| revision | 5/5 | 7/11 | 1/5 | 24/30 | 14/25 | 0/10 | 0/15 |
| previous | 4/5 | 5/11 | 1/5 | 20/30 | 9/25 | 0/10 | 0/15 |
| lexical | 4/5 | 5/11 | 1/5 | 15/30 | 2/25 | 0/10 | 0/15 |
| qualified | 5/5 | 7/11 | 1/5 | 24/30 | 14/25 | 1/10 | 0/15 |

## Matched changes

Each cell shows wins / ties / losses for the first reader listed. First, complete and exact use the same 75 positives. Abstention uses the same 25 negatives.

| Pair | First | Complete | Exact | Abstention |
| --- | ---: | ---: | ---: | ---: |
| revision vs previous | 8/61/6 | 12/62/1 | 2/72/1 | 0/25/0 |
| revision vs lexical | 28/45/2 | 21/54/0 | 7/68/0 | 0/25/0 |
| revision vs qualified | 1/74/0 | 1/74/0 | 0/73/2 | 0/24/1 |
| previous vs lexical | 27/45/3 | 15/55/5 | 6/69/0 | 0/25/0 |
| previous vs qualified | 7/60/8 | 2/61/12 | 1/70/4 | 0/24/1 |
| lexical vs qualified | 3/44/28 | 1/53/21 | 0/66/9 | 0/24/1 |

## Each field separately

Cells give complete positive sets / correct empty packets. Denominators are 15 / 5.

| Field | revision | previous | lexical | qualified |
| --- | ---: | ---: | ---: | ---: |
| engineering | 13/0 | 10/0 | 8/0 | 13/0 |
| geography | 12/0 | 10/0 | 9/0 | 11/0 |
| linguistics | 11/0 | 11/0 | 6/0 | 11/0 |
| mathematics | 11/0 | 5/0 | 5/0 | 11/1 |
| physics | 12/0 | 12/0 | 10/0 | 12/0 |

## Leaving one field out

Cells give complete positive sets / correct empty packets. Denominators are 60 / 20.

| Excluded | revision | previous | lexical | qualified |
| --- | ---: | ---: | ---: | ---: |
| engineering | 46/0 | 38/0 | 30/0 | 45/1 |
| geography | 47/0 | 38/0 | 29/0 | 47/1 |
| linguistics | 48/0 | 37/0 | 32/0 | 47/1 |
| mathematics | 48/0 | 43/0 | 33/0 | 47/0 |
| physics | 47/0 | 36/0 | 28/0 | 46/1 |

## Time and delivered bytes

Medians across four rotations of all 100 queries. CPU and lookup time cover the reader function. Elapsed includes process startup, input and output. Bytes normalize only the random store prefix before mapping locator IDs. Denominators include every query and its cost, even when the answer was absent. Cost per success uses complete positive sets.

| Reader | CPU ms | Lookup s | Elapsed s | Bytes | CPU ms / complete | Bytes / complete |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| revision | 1316.12 | 3.538 | 3.866 | 177910 | 22.31 | 3015.4 |
| previous | 1288.21 | 3.558 | 3.886 | 162745 | 26.84 | 3390.5 |
| lexical | 1292.65 | 3.569 | 3.988 | 196653 | 34.02 | 5175.1 |
| qualified | 1286.12 | 3.271 | 3.683 | 159100 | 22.17 | 2743.1 |

Preparation used 186.830 elapsed seconds and 69.199 child CPU seconds. The separate full-runtime parity pass used 1310.90 CPU ms, 3.048 lookup seconds and 3.293 elapsed seconds, delivering 177910 bytes. These calls use no inference.

## Differences worth inspecting

Question IDs identify the exact entries in [the released catalogue](cases/catalogue.json).

* revision gains 8 first against previous on `nijz4lby973q`, `ar1i7gngt9nr`, `xsuwkx4ofp09`, `bn9wbbmq6f39`, `wwegxsb5n0my`, `h4bsbb646qls`, `z2mh8gr4cw7w`, `dqt5bsvengc0`.
* revision loses 6 first against previous on `ii1vlapn7bj7`, `lzfr830x7kw7`, `y8a1ra0couhe`, `b6ixf3cgoxqo`, `qa48ln8s0eop`, `rsby6yrqt3zs`.
* revision gains 12 complete against previous on `qqrxe5mfoarp`, `srava6ppmvel`, `ar1i7gngt9nr`, `x0uxpujqp9pq`, `o4cnq8i6n4nb`, `bn9wbbmq6f39`, `wwegxsb5n0my`, `xz2tcop8fw32`, `h4bsbb646qls`, `z2mh8gr4cw7w`, `y33kumljy27w`, `erigigq4iyqj`.
* revision loses 1 complete against previous on `ykub9kvntipo`.
* revision gains 2 exact against previous on `x0uxpujqp9pq`, `bn9wbbmq6f39`.
* revision loses 1 exact against previous on `ykub9kvntipo`.
* qualified loses 1 first against revision on `br971fph7dej`.
* qualified loses 1 complete against revision on `br971fph7dej`.
* qualified gains 2 exact against revision on `v0orlxiit41m`, `ivxng4i39ggb`.
