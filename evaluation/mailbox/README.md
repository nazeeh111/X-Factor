# Hand off a scientific answer without starting an interpreter to wait for it

The built-in file exchange now publishes the same request in the research process and waits for the response under the configured time limit. The file format, identifier, response validation, working directory and checker are unchanged. The command recognizer requires the absolute path to this installation, its interpreter, the request verb and one absolute mailbox directory. Other commands still run in the ordinary process adapter.

A [live responder test](../../tests/test_mailbox_config.py) timed out twice locally while competing jobs were running. In that configuration each mailbox read started an interpreter to supervise another interpreter waiting for an answer. This comparison tests how much that choice costs on the same machine.

## Two comparisons on a busy host

| Time per command | Method | Verified / calls to the test | Total child CPU s | Total wall s | Child CPU s per verified | Wall s per verified |
|---|---|---:|---:|---:|---:|---:|
| 1.5 s | Subprocess | 0 / 8 | 8.85 | 64.90 | undefined | undefined |
| 1.5 s | Direct | 8 / 8 | 11.31 | 85.88 | 1.41 | 10.74 |
| 5 s | Subprocess | 8 / 8 | 16.02 | 104.32 | 2.00 | 13.04 |
| 5 s | Direct | 8 / 8 | 10.94 | 94.43 | 1.37 | 11.80 |

The [first comparison](observations.jsonl) uses the unchanged 1.5-second limit. Six subprocess results failed with a timeout. Two raised test errors without a more specific diagnosis in the log. Those two are included in cost and failure counts. The fastest failed attempt took about three seconds. At short deadlines, earlier termination can cost less than finishing the task. After seeing those failures we repeated the comparison with [five seconds](longer.jsonl) to allow both versions to finish. The direct route used less child CPU and elapsed time in all eight longer pairs. The five-second results are a follow-up on the same cases. There is no estimate of deadline reliability on a quiet machine or of reasoning quality.

Each timing includes setup, an **intentional** first timeout before any reply, a one-round extension and the complete recovery attempt. The host either leaves an answer before resume or waits until the same request shows the updated budget. The first certificate claims a cost of 8 and violates an edge bound. The second must verify cost 7. The test also checks the unchanged ID, remaining allowance, saved configuration and verification inputs. It uses real files and scripts with two predetermined answers, zero inference calls and no human action inside the tests. The two cases were each run in four blocks, reversing case and method order. Both methods used the same tests in fresh processes. Child CPU covers the launched research programs, responders and their waited-for subprocesses. It excludes the driving test process. The elapsed total includes its waiting and cleanup. Interpreter startup for the test driver, extracting the [earlier version](https://github.com/nazeeh111/X-Factor/tree/fa4d58f879067b2b6cc365119ba1319fb23b43f0), development and review are outside the measurement. Other work on the host, including large numerical experiments, affected elapsed times.

## Replay

Use Python 3.10 or later and a full Git checkout for the version comparison. The first two commands check the archived schedules, settings, paired version hashes and measurements. The other two repeat the live exchange. The timed direct version is pinned to [2b48fc7](https://github.com/nazeeh111/X-Factor/tree/2b48fc733453f4b984532ec6df2ad133e82cbdb3). Add `--current` to a measurement for a comparison with your working copy. Logs are exclusive-create files.

```sh
python3 -IBS evaluation/mailbox/compare.py
python3 -IBS evaluation/mailbox/compare.py --timeout 5
python3 -IBS evaluation/mailbox/compare.py --measure quick.jsonl
python3 -IBS evaluation/mailbox/compare.py --timeout 5 --measure longer.jsonl
```

The direct reader accepts regular files and reads at most 1 MiB plus a sentinel byte from an answer. A malformed or oversized model answer is handled like any other rejected model response. A conflicting publication or timeout leaves the pending request available. Use a local filesystem. A blocked filesystem operation itself can extend elapsed time past a polling deadline.
