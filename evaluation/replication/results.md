# Scheduled outcomes

## Evidence

Mean score is numerical partial credit on a 0–1 scale. Full means every scientific check passed. Replay means the clean solver output matched the submitted answer, even when wrong. Verified also requires a supported method and intact trial. The report column counts verified results with a report. Ledger counts observed procedure completion, independent of correctness.

| Assignment | N | Submitted | Mean | Full | Replay | Verified | With report | Ledger |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| loop (exploratory) | 12 | 11 | 0.92 | 11 | 11 | 11 | 11 | — |
| auto | 12 | 10 | 0.81 | 9 | 10 | 9 | 9 | — |
| candidate | 12 | 8 | 0.67 | 8 | 8 | 8 | 8 | 7 |
| fresh | 6 | 4 | 0.67 | 4 | 4 | 4 | 4 | 4 |
| frozen | 12 | 9 | 0.75 | 9 | 9 | 9 | 9 | 7 |
| native | 12 | 10 | 0.83 | 10 | 10 | 10 | 9 | — |
| candidate (technical) | 2 | 1 | 0.50 | 1 | 1 | 1 | 1 | 1 |

## Time and yield

All times are in seconds. Endpoint is the median observation time of the selected answer among nonempty submissions. Elapsed includes failed windows, measured from opening through closure. A missed start retains its full allowance and has zero opened seconds. Use allowance to compare at a fixed cost.

| Assignment | Allowed | Elapsed | Endpoint | Verified per allowed hour | Allowed per verified | Elapsed per verified |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| loop (exploratory) | 2520 | 2329.54 | 90.65 | 15.71 | 229.09 | 211.78 |
| auto | 2520 | 2393.01 | 140.68 | 12.86 | 280.00 | 265.89 |
| candidate | 2520 | 2073.03 | 92.71 | 11.43 | 315.00 | 259.13 |
| fresh | 1080 | 1059.73 | 108.56 | 13.33 | 270.00 | 264.93 |
| frozen | 2520 | 2425.78 | 140.24 | 12.86 | 280.00 | 269.53 |
| native | 2520 | 2272.71 | 121.90 | 14.29 | 252.00 | 227.27 |
| candidate (technical) | 420 | 392.09 | 194.22 | 8.57 | 420.00 | 392.09 |

## Additional costs

Setup and wait precede opening. Close covers observed controller work after closure. Sums use available measurements. Launches and errors are foreground scientific commands. Open counts launches missing exits. No CPU counts windows with no completed measurement. CPU totals are lower bounds on local work. Replay uses a fresh process per solver.

| Assignment | Setup | Wait | Close | Launches | Errors | Open | No CPU | Tool CPU | Replay CPU | Replay elapsed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| loop (exploratory) | 9.50 | 7444.95 | 0.33 | 77 | 4 | 0 | 0 | 16.15 | 4.58 | 210.67 |
| auto | 49.05 | 4469.72 | 0.78 | 43 | 4 | 0 | 1 | 10.85 | 3.02 | 143.23 |
| candidate | 39.25 | 4157.79 | 1.13 | 38 | 0 | 1 | 2 | 13.66 | 3.22 | 160.06 |
| fresh | 25.64 | 5908.53 | 0.32 | 22 | 1 | 0 | 0 | 9.61 | 1.20 | 59.71 |
| frozen | 41.30 | 5467.71 | 2.07 | 37 | 1 | 1 | 2 | 16.13 | 5.91 | 281.64 |
| native | 19.61 | 5068.10 | 0.53 | 33 | 2 | 0 | 2 | 10.80 | 2.07 | 90.86 |
| candidate (technical) | 3.16 | 1616.28 | 0.15 | 3 | 0 | 0 | 1 | 1.04 | 0.08 | 1.98 |

## Paired verified outcomes

Each comparison is from the perspective of **candidate**. Pair on task, repeat and stage. The final column is the range of differences in percentage points when leaving out one task at a time. It is a sensitivity check across three tasks. No population confidence interval follows.

| Other assignment | Pairs | Wins | Ties | Losses | Difference per allowed hour | Omit one task |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| auto | 12 | 1 | 9 | 2 | -1.43 | -12.5 to +0.0 |
| fresh | 6 | 0 | 6 | 0 | 0.00 | +0.0 to +0.0 |
| frozen | 12 | 1 | 9 | 2 | -1.43 | -25.0 to +12.5 |
| native | 12 | 1 | 8 | 3 | -2.86 | -25.0 to +0.0 |

| Task · repeat · stage | auto | candidate | fresh | frozen | native |
| --- | ---: | ---: | ---: | ---: | ---: |
| R01 · 1 · 1 | 1 | 0 | — | 1 | 1 |
| R01 · 1 · 2 | 0 | 0 | 0 | 1 | 1 |
| R01 · 2 · 1 | 1 | 1 | — | 1 | 1 |
| R01 · 2 · 2 | 0 | 0 | 0 | 0 | 0 |
| R02 · 1 · 1 | 1 | 0 | — | 0 | 1 |
| R02 · 1 · 2 | 0 | 1 | 1 | 0 | 0 |
| R02 · 2 · 1 | 1 | 1 | — | 1 | 1 |
| R02 · 2 · 2 | 1 | 1 | 1 | 1 | 1 |
| R03 · 1 · 1 | 1 | 1 | — | 1 | 1 |
| R03 · 1 · 2 | 1 | 1 | 1 | 1 | 1 |
| R03 · 2 · 1 | 1 | 1 | — | 1 | 1 |
| R03 · 2 · 2 | 1 | 1 | 1 | 1 | 1 |

## All windows

Rows follow registration order. A dash indicates no observation or an inapplicable field.

| ID | Assignment | Task | Block | Stage | Stop | Score | Method | Replay | Verified | Endpoint | Elapsed | CPU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| a68ea817251 | auto | R01 | 1 | 1 | deadline | 1.00 | supported | 1 | 1 | 142.75 | 240.00 | 0.31 |
| a68ea817252 | auto | R01 | 1 | 2 | deadline | 0.68 | incomplete | 1 | 0 | 176.46 | 180.00 | 0.20 |
| 4a94524a011 | native | R01 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 102.47 | 215.68 | 0.31 |
| 4a94524a012 | native | R01 | 1 | 2 | participant | 1.00 | supported | 1 | 1 | 160.60 | 166.33 | 0.24 |
| b3bf5a7afd1 | frozen | R01 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 176.19 | 222.97 | 1.18 |
| b3bf5a7afd2 | frozen | R01 | 1 | 2 | participant | 1.00 | supported | 1 | 1 | 174.01 | 175.68 | 0.43 |
| 6262b603be1 | candidate | R01 | 1 | 1 | no_start | 0.00 | absent | 0 | 0 | — | 0.00 | — |
| 6262b603be2 | candidate | R01 | 1 | 2 | deadline | 0.00 | absent | 0 | 0 | — | 180.00 | 0.39 |
| 787e1a83452 | fresh | R01 | 1 | 2 | deadline | 0.00 | absent | 0 | 0 | — | 180.00 | 0.32 |
| 477f5fc9c91 | candidate | R01 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 108.13 | 219.78 | 1.03 |
| 477f5fc9c92 | candidate | R01 | 2 | 2 | deadline | 0.00 | absent | 0 | 0 | — | 180.00 | — |
| e466006b261 | frozen | R01 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 98.48 | 229.81 | 0.94 |
| e466006b262 | frozen | R01 | 2 | 2 | deadline | 0.00 | absent | 0 | 0 | — | 180.00 | — |
| 57ff2fa57e1 | native | R01 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 136.04 | 215.33 | 0.38 |
| 57ff2fa57e2 | native | R01 | 2 | 2 | deadline | 0.00 | absent | 0 | 0 | — | 180.00 | — |
| 86bd58983f1 | auto | R01 | 2 | 1 | deadline | 1.00 | supported | 1 | 1 | 138.61 | 240.00 | 0.42 |
| 86bd58983f2 | auto | R01 | 2 | 2 | deadline | 0.00 | incomplete | 0 | 0 | — | 180.00 | 0.37 |
| b837eb0e592 | fresh | R01 | 2 | 2 | deadline | 0.00 | absent | 0 | 0 | — | 180.00 | 0.41 |
| bd3bf2821c1 | native | R02 | 1 | 1 | deadline | 1.00 | supported | 1 | 1 | 124.32 | 240.00 | 0.20 |
| bd3bf2821c2 | native | R02 | 1 | 2 | deadline | 0.00 | absent | 0 | 0 | — | 180.00 | — |
| 94234e071f1 | frozen | R02 | 1 | 1 | deadline | 0.00 | absent | 0 | 0 | — | 240.00 | — |
| 94234e071f2 | frozen | R02 | 1 | 2 | interruption | 0.00 | absent | 0 | 0 | — | 180.00 | 0.30 |
| d00d9f52901 | auto | R02 | 1 | 1 | deadline | 1.00 | supported | 1 | 1 | 238.18 | 240.00 | 0.29 |
| d00d9f52902 | auto | R02 | 1 | 2 | interruption | 0.00 | absent | 0 | 0 | — | 180.00 | — |
| 5c24149e961 | candidate | R02 | 1 | 1 | deadline | 0.00 | supported | 0 | 0 | — | 240.00 | 0.41 |
| 5c24149e962 | candidate | R02 | 1 | 2 | participant | 1.00 | supported | 1 | 1 | 79.73 | 156.82 | 1.67 |
| a48077368a2 | fresh | R02 | 1 | 2 | participant | 1.00 | supported | 1 | 1 | 112.73 | 179.21 | 1.75 |
| 66faddd59a1 | candidate | R02 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 94.56 | 215.44 | 1.32 |
| 66faddd59a2 | candidate | R02 | 2 | 2 | participant | 1.00 | supported | 1 | 1 | 127.06 | 170.48 | 0.88 |
| 2c1326018c1 | auto | R02 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 113.97 | 217.05 | 0.77 |
| 2c1326018c2 | auto | R02 | 2 | 2 | participant | 1.00 | supported | 1 | 1 | 158.18 | 174.68 | 0.90 |
| e75a8bbd041 | frozen | R02 | 2 | 1 | deadline | 1.00 | supported | 1 | 1 | 94.20 | 240.00 | 1.24 |
| e75a8bbd042 | frozen | R02 | 2 | 2 | deadline | 1.00 | supported | 1 | 1 | 135.49 | 180.00 | 0.63 |
| d9fef9f2831 | native | R02 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 107.16 | 173.67 | 0.33 |
| d9fef9f2832 | native | R02 | 2 | 2 | participant | 1.00 | supported | 1 | 1 | 67.49 | 163.75 | 0.79 |
| a14daab5432 | fresh | R02 | 2 | 2 | participant | 1.00 | supported | 1 | 1 | 61.32 | 168.08 | 1.22 |
| 49a168ecd31 | frozen | R03 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 144.95 | 221.11 | 1.56 |
| 49a168ecd32 | frozen | R03 | 1 | 2 | participant | 1.00 | supported | 1 | 1 | 144.92 | 175.73 | 2.75 |
| 492e3474811 | native | R03 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 149.70 | 213.61 | 1.53 |
| 492e3474812 | native | R03 | 1 | 2 | participant | 1.00 | supported | 1 | 1 | 119.49 | 165.12 | 3.76 |
| 3ecb059c3c1 | auto | R03 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 101.73 | 220.40 | 2.06 |
| 3ecb059c3c2 | auto | R03 | 1 | 2 | participant | 1.00 | supported | 1 | 1 | 96.06 | 159.65 | 1.39 |
| ef0065f6091 | candidate | R03 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 90.86 | 205.05 | 2.19 |
| ef0065f6092 | candidate | R03 | 1 | 2 | participant | 1.00 | supported | 1 | 1 | 88.87 | 151.79 | 1.91 |
| 1135ddba282 | fresh | R03 | 1 | 2 | participant | 1.00 | supported | 1 | 1 | 104.39 | 172.44 | 2.44 |
| 13c76278831 | candidate | R03 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 124.84 | 208.43 | 1.98 |
| 13c76278832 | candidate | R03 | 2 | 2 | participant | 1.00 | supported | 1 | 1 | 68.03 | 145.22 | 1.88 |
| 04f30751ae1 | auto | R03 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 143.87 | 200.98 | 2.39 |
| 04f30751ae2 | auto | R03 | 2 | 2 | participant | 1.00 | supported | 1 | 1 | 94.78 | 160.25 | 1.73 |
| 9764da6f701 | native | R03 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 166.24 | 215.32 | 1.72 |
| 9764da6f702 | native | R03 | 2 | 2 | participant | 1.00 | supported | 1 | 1 | 88.35 | 143.88 | 1.53 |
| d3476daf4c1 | frozen | R03 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 130.07 | 210.78 | 3.76 |
| d3476daf4c2 | frozen | R03 | 2 | 2 | participant | 1.00 | supported | 1 | 1 | 140.24 | 169.71 | 3.34 |
| 14a31fc76c2 | fresh | R03 | 2 | 2 | deadline | 1.00 | supported | 1 | 1 | 141.63 | 180.00 | 3.48 |
| e256639d071 | loop (exploratory) | R01 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 95.81 | 211.84 | 1.61 |
| e256639d072 | loop (exploratory) | R01 | 1 | 2 | participant | 1.00 | supported | 1 | 1 | 57.03 | 175.45 | 0.85 |
| e8026197831 | loop (exploratory) | R01 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 72.53 | 209.91 | 1.09 |
| e8026197832 | loop (exploratory) | R01 | 2 | 2 | participant | 1.00 | supported | 1 | 1 | 76.22 | 145.99 | 0.53 |
| c7472e3b631 | loop (exploratory) | R02 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 90.65 | 226.74 | 2.03 |
| c7472e3b632 | loop (exploratory) | R02 | 1 | 2 | deadline | 1.00 | supported | 1 | 1 | 71.40 | 180.00 | 1.15 |
| 4ae70694841 | loop (exploratory) | R02 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 88.38 | 203.98 | 0.75 |
| 4ae70694842 | loop (exploratory) | R02 | 2 | 2 | deadline | 0.00 | supported | 0 | 0 | — | 180.00 | 0.84 |
| d8e03666961 | loop (exploratory) | R03 | 1 | 1 | deadline | 1.00 | supported | 1 | 1 | 183.72 | 240.00 | 1.72 |
| d8e03666962 | loop (exploratory) | R03 | 1 | 2 | participant | 1.00 | supported | 1 | 1 | 118.36 | 170.14 | 3.04 |
| 2a06a082091 | loop (exploratory) | R03 | 2 | 1 | participant | 1.00 | supported | 1 | 1 | 131.75 | 221.77 | 1.48 |
| 2a06a082092 | loop (exploratory) | R03 | 2 | 2 | participant | 1.00 | supported | 1 | 1 | 106.43 | 163.71 | 1.08 |
| retry-6262b603be1 | candidate (technical) | R01 | 1 | 1 | participant | 1.00 | supported | 1 | 1 | 194.22 | 212.09 | 1.04 |
| retry-6262b603be2 | candidate (technical) | R01 | 1 | 2 | deadline | 0.00 | absent | 0 | 0 | — | 180.00 | — |
