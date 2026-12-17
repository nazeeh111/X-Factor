# Development and training controls

The figures are parts per million of the exact worst-case determinant, followed by the number of panels attaining the optimum. Each column uses twelve panels.

| Expression | Development L=1 | Public L=1 | Development L=2 | Public L=2 |
|---|---:|---:|---:|---:|
| `d` | 864453 / 5 | 800300 / 3 | 768716 / 3 | 653276 / 1 |
| `w*1000000+d` | 912773 / 5 | 827916 / 4 | 822781 / 2 | 768377 / 3 |
| `b if k<n else w` | 906129 / 6 | 826670 / 3 | 767670 / 3 | 688944 / 2 |
| `q` | 764436 / 1 | 671083 / 0 | 622484 / 2 | 456698 / 0 |
| `w if k==n else s` | 957934 / 8 | 881400 / 4 | 904316 / 5 | 661400 / 1 |
| `p if k<n else w` | 845365 / 5 | 925360 / 5 | 795459 / 3 | 829062 / 4 |
| `(w+b)*(w+d)` | 957399 / 8 | 969772 / 8 | 931868 / 4 | 910448 / 5 |

The best simple control in this table on public training can still fall to 781,286 ppm on a single panel under one loss and 725,601 under two. A favorable average can hide a poor individual design. All controls were kept outside participant desks.
