# Simultaneous corrections

Three tasks × three rotations. Totals include every completed observation. The interrupted observation has unknown cost. The last column counts the original run where it survives.

## Correction only

| Method | Verified | Proposals | Checks | Retests | CPU s | Elapsed s | Commands | Submitted B | Returned B | Kept B |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| selective | 9/9 | 126 | 159 | 33 | 36.589 | 598.266 | 162 | 49599 | 2387568 | 418573 |
| all | 8/9 | 111 | 176 | 65 | 46.376 | 951.522 | 143 | 43901 | 2120542 | 401209 |
| fresh | 9/9 | 180 | 180 | 0 | 43.219 | 773.343 | 216 | 68463 | 1872627 | 465336 |

Recorded cost per verified result was selective 4.065 CPU s and 17.67 checks, all 5.797 CPU s and 22.00 checks, fresh 4.802 CPU s and 20.00 checks. All-eligible costs are lower bounds because one slot was lost.

For the first method, counts give lower / tied / higher costs on completed pairs. The final column gives the median paired CPU difference and its range in seconds.

| Pair | Pairs | Checks | CPU | Elapsed | Submitted | Returned | Kept | CPU difference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| selective vs all | 8 | 8/0/0 | 8/0/0 | 8/0/0 | 0/8/0 | 8/0/0 | 8/0/0 | -1.370 [-4.626, -0.290] |
| selective vs fresh | 9 | 9/0/0 | 6/0/3 | 6/0/3 | 9/0/0 | 0/0/9 | 9/0/0 | -0.246 [-4.106, +0.271] |
| all vs fresh | 8 | 0/0/8 | 0/0/8 | 0/0/8 | 8/0/0 | 0/0/8 | 8/0/0 | +0.596 [+0.350, +1.677] |

## Initial work and correction

| Method | Verified | Proposals | Checks | Retests | CPU s | Elapsed s | Commands | Submitted B | Returned B | Kept B |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| selective | 9/9 | 306 | 339 | 33 | 76.947 | 1223.440 | 378 | 118056 | 4260294 | 418573 |
| all | 8/9 | 271 | 336 | 65 | 88.538 | 1763.010 | 335 | 105009 | 3792372 | 401209 |
| fresh | 9/9 | 360 | 360 | 0 | 88.181 | 1614.400 | 432 | 136920 | 3745353 | 465336 |

Recorded cost per verified result was selective 8.550 CPU s and 37.67 checks, all 11.067 CPU s and 42.00 checks, fresh 9.798 CPU s and 40.00 checks. All-eligible costs are lower bounds because one slot was lost.

For the first method, counts give lower / tied / higher costs on completed pairs. The final column gives the median paired CPU difference and its range in seconds.

| Pair | Pairs | Checks | CPU | Elapsed | Submitted | Returned | Kept | CPU difference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| selective vs all | 8 | 8/0/0 | 8/0/0 | 8/0/0 | 0/8/0 | 8/0/0 | 8/0/0 | -1.713 [-6.594, -0.230] |
| selective vs fresh | 9 | 9/0/0 | 6/0/3 | 7/0/2 | 9/0/0 | 0/0/9 | 9/0/0 | -0.187 [-5.724, +0.421] |
| all vs fresh | 8 | 0/0/8 | 0/0/8 | 0/0/8 | 8/0/0 | 0/0/8 | 8/0/0 | +0.854 [+0.396, +1.715] |

Direct calculation succeeded 9/9 times. Both calculators together used 0.351 CPU s for the changed inputs, 0.705 CPU s for both versions. These calculations do not maintain a research record.

The separate all-eligible mathematics repeat succeeded with 22 checks, 4.044 CPU s and 42.644 elapsed s for the correction. It is excluded from the primary counts.

## Trace before repair

| Task | Input changes | Broken links | Full bytes | Compact bytes | Full tokens | Compact tokens |
|---|---:|---:|---:|---:|---:|---:|
| math | 4 | 29 | 26523 | 3027 | 10227 | 911 |
| science | 6 | 28 | 28116 | 3309 | 11358 | 993 |
| engineering | 5 | 19 | 27041 | 2458 | 10536 | 735 |

Compact output used 8,794 of 81,680 bytes, down 89.2%.
Compact output used 2,639 of 32,121 tokens, down 91.8%.

All 12 edit sequences reached their final independent answer. Both orders and the outage count as controls. Only the three single-step dual changes enter the size comparison. Token counts use o200k_base. See the [methods and limitations](README.md).
