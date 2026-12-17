# Scheduled outcomes

## Evidence

Mean score is numerical partial credit on a 0–1 scale. Full means every scientific check passed. Replay means the clean solver output matched the submitted answer, even when wrong. Verified also requires a supported method and intact trial. The report column counts verified results with a report. Ledger counts observed procedure completion, independent of correctness.

| Assignment | N | Submitted | Mean | Full | Replay | Verified | With report | Ledger |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| auto | 6 | 5 | 0.83 | 5 | 5 | 5 | 5 | — |
| candidate | 6 | 6 | 1.00 | 6 | 6 | 6 | 6 | 6 |
| frozen | 6 | 6 | 1.00 | 6 | 6 | 6 | 6 | 5 |
| native | 6 | 6 | 1.00 | 6 | 6 | 6 | 6 | — |
| packet | 6 | 6 | 1.00 | 6 | 6 | 6 | 6 | 6 |
| record | 6 | 6 | 1.00 | 6 | 6 | 6 | 6 | 6 |

## Time and yield

All times are in seconds. Endpoint is the median observation time of the selected answer among nonempty submissions. Elapsed includes failed windows, measured from opening through closure. A missed start retains its full allowance and has zero opened seconds. Use allowance to compare at a fixed cost.

| Assignment | Allowed | Elapsed | Endpoint | Verified per allowed hour | Allowed per verified | Elapsed per verified |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| auto | 3600 | 3317.36 | 242.65 | 5.00 | 720.00 | 663.47 |
| candidate | 3600 | 3273.79 | 259.33 | 6.00 | 600.00 | 545.63 |
| frozen | 3600 | 3208.23 | 197.64 | 6.00 | 600.00 | 534.71 |
| native | 3600 | 3228.74 | 161.62 | 6.00 | 600.00 | 538.12 |
| packet | 3600 | 3136.83 | 220.61 | 6.00 | 600.00 | 522.81 |
| record | 3600 | 3240.98 | 175.84 | 6.00 | 600.00 | 540.16 |

## Additional costs

Setup and wait precede opening. Close covers observed controller work after closure. Sums use available measurements. Launches and errors are foreground scientific commands. Open counts launches missing exits. No CPU counts windows with no completed measurement. CPU totals are lower bounds on local work. Replay uses a fresh process per solver.

| Assignment | Setup | Wait | Close | Launches | Errors | Open | No CPU | Tool CPU | Replay CPU | Replay elapsed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| auto | 27.15 | 8844.70 | 0.26 | 32 | 3 | 0 | 0 | 12.52 | 2.99 | 153.48 |
| candidate | 18.53 | 9493.15 | 5.59 | 42 | 4 | 0 | 0 | 19.46 | 1.32 | 55.59 |
| frozen | 15.04 | 9365.31 | 1.84 | 40 | 3 | 0 | 0 | 20.49 | 1.32 | 59.46 |
| native | 6.60 | 7734.12 | 0.86 | 33 | 0 | 0 | 0 | 9.12 | 1.08 | 43.24 |
| packet | 17.53 | 10221.58 | 0.74 | 48 | 1 | 0 | 0 | 15.93 | 1.79 | 77.52 |
| record | 18.73 | 9619.15 | 1.22 | 46 | 0 | 0 | 0 | 14.18 | 1.09 | 41.61 |

## Paired verified outcomes

Each comparison is from the perspective of **record**. Pair on task, repeat and stage. The final column is the range of differences in percentage points when leaving out one task at a time. It is a sensitivity check across three tasks. No population confidence interval follows.

| Other assignment | Pairs | Wins | Ties | Losses | Difference per allowed hour | Omit one task |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| auto | 6 | 1 | 5 | 0 | 1.00 | +0.0 to +25.0 |
| candidate | 6 | 0 | 6 | 0 | 0.00 | +0.0 to +0.0 |
| frozen | 6 | 0 | 6 | 0 | 0.00 | +0.0 to +0.0 |
| native | 6 | 0 | 6 | 0 | 0.00 | +0.0 to +0.0 |
| packet | 6 | 0 | 6 | 0 | 0.00 | +0.0 to +0.0 |

| Task · repeat · stage | auto | candidate | frozen | native | packet | record |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R04 · 1 · 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| R04 · 2 · 1 | 0 | 1 | 1 | 1 | 1 | 1 |
| R05 · 1 · 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| R05 · 2 · 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| R06 · 1 · 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| R06 · 2 · 1 | 1 | 1 | 1 | 1 | 1 | 1 |

## All windows

Rows follow registration order. A dash indicates no observation or an inapplicable field.

| ID | Assignment | Task | Block | Stage | Stop | Score | Method | Replay | Verified | Endpoint | Elapsed | CPU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bdfbcb3196e8 | candidate | R04 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 410.56 | 551.08 | 5.68 |
| b5b75800dd7f | auto | R04 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 321.57 | 552.27 | 2.93 |
| 28eead979e18 | packet | R04 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 246.62 | 567.37 | 5.29 |
| 5046e66a1521 | native | R04 | 1 | 1 | deadline | 1.00 | supported | 1 | 1 | 142.11 | 600.00 | 2.87 |
| 1a403629cca1 | frozen | R04 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 193.67 | 594.56 | 6.75 |
| 13ff6955136b | record | R04 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 242.94 | 554.89 | 3.90 |
| bee87ae08854 | record | R04 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 160.31 | 564.61 | 3.68 |
| bcc2cf1a7227 | frozen | R04 | 2 | 1 | deadline | 1.00 | supported | 1 | 1 | 210.35 | 600.00 | 6.76 |
| 49d13e464dca | native | R04 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 197.43 | 564.04 | 2.62 |
| 6ca9403d8146 | packet | R04 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 226.97 | 572.91 | 3.49 |
| acf7f9428c65 | auto | R04 | 2 | 1 | deadline | 0.00 | supported | 0 | 0 | — | 600.00 | 6.18 |
| a781fde12fb2 | candidate | R04 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 509.95 | 560.71 | 6.18 |
| ad3a4da5b84c | frozen | R05 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 214.61 | 586.97 | 1.87 |
| b19240d7cb89 | candidate | R05 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 267.76 | 587.29 | 1.71 |
| cfeafeb4499c | record | R05 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 239.70 | 553.62 | 1.13 |
| 09d0a64c8b21 | packet | R05 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 272.35 | 528.29 | 1.61 |
| 80112e396ae1 | native | R05 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 171.92 | 552.41 | 0.53 |
| dd147e0fb7e5 | auto | R05 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 242.65 | 566.76 | 0.91 |
| dd3ed5b5cfae | auto | R05 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 302.52 | 582.22 | 0.53 |
| ca747fbd2a93 | native | R05 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 228.95 | 494.49 | 0.59 |
| 9d356fc1edd9 | packet | R05 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 214.25 | 423.36 | 1.78 |
| a1b41a1b8f73 | record | R05 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 178.95 | 530.04 | 1.66 |
| ba421a710742 | candidate | R05 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 250.90 | 545.67 | 2.14 |
| 72f401d74757 | frozen | R05 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 201.61 | 450.25 | 1.46 |
| d5f41cc13135 | frozen | R06 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 174.14 | 437.34 | 1.55 |
| 663f8eca9bec | candidate | R06 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 105.46 | 530.22 | 2.10 |
| 98722c8cbcfa | record | R06 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 106.31 | 513.84 | 1.62 |
| b9d8e27aa1a0 | native | R06 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 106.96 | 505.00 | 0.99 |
| bd2d1355ef7f | auto | R06 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 173.46 | 532.53 | 0.86 |
| e8184b6d67de | packet | R06 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 98.95 | 482.80 | 1.63 |
| c9360463afe4 | packet | R06 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 120.74 | 562.09 | 2.15 |
| da9b2c8a4193 | auto | R06 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 178.04 | 483.57 | 1.10 |
| 540324c465e5 | native | R06 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 151.32 | 512.80 | 1.53 |
| 41c1777a9f71 | record | R06 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 172.74 | 523.98 | 2.18 |
| 720d58b1fbdd | candidate | R06 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 174.64 | 498.82 | 1.67 |
| 6ec26a368a25 | frozen | R06 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 147.13 | 539.12 | 2.10 |
