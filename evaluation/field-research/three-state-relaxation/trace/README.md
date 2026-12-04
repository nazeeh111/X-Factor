# Scientific checkpoints

This directory contains minimized scientific records.

| File | Retained evidence |
| --- | --- |
| `checkpoints.json` | Research objective, scientific input hashes and replay scope |
| `exact-check.json` | Exact checker status, certified statement, rational modal quantities and registered evidence hashes |
| `numerical-benchmark.json` | 60-digit numerical cooling benchmark, rates and crossing bracket |

The surrounding `work/` directory supplies executable calculations, exact inputs, control cases, published parameters and both 60- and 90-digit expected results. The parent `replay.py` rechecks these files. Its optional engine check uses separately authored offline fixtures.

Host prompts, generated request packets, full host responses, request IDs, session status, reports and writing exports are excluded. The scientific replay does not reconstruct the original conversation or verify its historical literature-search actions.
