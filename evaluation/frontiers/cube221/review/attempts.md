# Computational record

[The receipt ledger](resources.jsonl) includes the earlier catalogue, the two earlier order-112 computations and jobs measured during this review. Only completed runs enter the proof. The command lines use the original staging names. [The replay](replay.py) assembles their sources in a fresh directory.

| Group | Jobs | CPU seconds | Sum of elapsed seconds | Peak MiB |
| --- | ---: | ---: | ---: | ---: |
| Earlier 113 catalogue reused here | 1 | 39.99 | 1,398.41 | 257.8 |
| Order-112 generation and exclusion, both dates | 23 | 855.32 | 13,400.61 | 26.8 |
| Full offline replay with controls and builds | 1 | 926.86 | 5,594.07 | 297.2 |
| Retained builds and controls | 21 | 47.31 | 466.98 | 134.6 |
| Exploration and superseded runs this review | 62 | 798.75 | 4,048.52 | 179.3 |
| All budgeted jobs in the new review | 102 | 2,323.91 | 14,947.54 | 297.2 |

The last row overlaps the earlier categories. Times include subprocess user and system CPU on the shared host. Summed elapsed time can include overlapping historical jobs. Resident memory uses the maximum reported by the host, in bytes converted to MiB. File checks, editing and orchestration outside the measured runs and subsequent installation checks are excluded. The earlier 113 and wider historical review costs are separate.

## Attempts and corrections

The first balanced traversal hit its CPU limit after 400.73 seconds while still processing the start of the catalogue. The records from this traversal were useful as local controls. Its unfinished coverage has no role in the exclusion. Several short pilots comparing local bounds, a coupled two-coordinate search and alternative traversals were capped for the same reason. In the ledger, exit −24 denotes the CPU limit.

The first face branch stopped with an error when one seven-vertex path allowed an opposite four-face of order eight. The corrected selector moved the one affected representative into the other file. A fresh traversal restarted from index zero. A separate test driver stopped when its fixed orientations did not include a required positive-width example. The corrected controls try every orientation of the cut before deleting a vertex. Both failed jobs carry exit −6.

The earlier independent workspace also contained partial tests of an alternative specified-direction bound. One earlier pilot reached its 25-second CPU cap, and an interrupted pilot was previously assigned an allowance of 40 seconds. Neither is an input or a new-review job.
