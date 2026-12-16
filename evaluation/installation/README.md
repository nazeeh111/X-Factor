# What does a working checkout cost?

The [sparse installation](../../docs/connect.md#set-up-project-z-in-a-project) kept **87 working files and 1.90 MB** including Git metadata. The complete checkout kept 2,490 files and 37.50 MB. All nine GitHub trials registered Codex, OpenCode and Claude Code in a project path with spaces. Each opened the same bounded question and returned its pending request unchanged on resume. This checks registration and the first native packet. It uses no model calls and makes no claim about an application's skill picker.

## Three rotating orders

These are per-method medians of the [nine branch checkouts](network.jsonl) of [the same commit](https://github.com/nazeeh111/Project-Z/tree/eecbd0433686a5f947dfbe5b5412ae006ec6dd91). Time is in seconds. The sparse time includes selecting the five folders. **Total** also includes counting all the files, checking the exact revision and initializing the destination. It should not be read as user wait time. Pack sizes count bytes in local pack files. Wire traffic, server CPU, filesystem blocks and host-model usage are unmeasured.

| Checkout | Files | Bytes with Git | Pack bytes | Clone wall | Clone child CPU | Exercise wall | Total wall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| complete | 2490 | 37,503,643 | 15,082,904 | 4.293 | 1.519 | 3.698 | 10.585 |
| shallow | 2490 | 35,808,039 | 13,447,771 | 3.972 | 1.381 | 3.937 | 10.867 |
| sparse | 87 | 1,901,358 | 560,023 | 2.236 | 0.427 | 3.343 | 5.643 |

Complete retains one branch with its history. Shallow retains its tip. Sparse adds a blob filter and checks out just the top level, skills, catalog, integrations, docs and examples. The comparison used one shared Mac, Git 2.54.0, sequential measurements, a rotated starting method and ordinary warm caches. Small samples and variable network and host load limit timing comparisons. The results measure this repository at this revision.

Across methods the nine measurements took 83.425 wall seconds and 23.667 local child CPU seconds. [Three earlier local pilots](pilot.jsonl) and [nine local trials](local.jsonl) returned the same opening but **all 12 failed** during automatic cleanup. The local environment denied removal of Git metadata. We retained subsequent trial directories. These failures add 97.097 wall and 31.806 child CPU seconds. A separate [exact-revision GitHub run](pinned.jsonl) and [local expansion run](expand.jsonl) passed all six checkouts. Expansion restored history, examples and tests, verified the route example, and preserved the opening, state, runtime and preferences byte checks. The 27 recorded measurements total 238.604 wall seconds and 75.288 child CPU seconds including failures. This excludes manual setup, follow-up and development. No human intervention inside a timed exercise was required.

## Check or repeat

```sh
python3 -IBS evaluation/installation/report.py
python3 -IBS evaluation/installation/compare.py local.jsonl --keep fresh --expand
```

The second command clones committed Git files locally. Run it from a checkout with history. Supply a local branch name via `--branch` if needed. The controller compares openings after omitting their per-run request IDs. Within a run the ID and the whole decoded packet must stay unchanged. Restoring the archive includes a new check of the checkpoint and preferences. Paths for the results file and the retained test installations must be unused. Omitting `--keep` requests automatic cleanup.

To test GitHub again after the branch moves, use a Git release with [revision cloning](https://git-scm.com/docs/git-clone). The detached revision has slightly different metadata. The original run instead passed both `--branch codex/project-x-research` and `--sha` to reject a branch change.

```sh
python3 -IBS evaluation/installation/compare.py network.jsonl --rounds 3 \
  --keep checkouts --remote https://github.com/nazeeh111/Project-Z.git \
  --sha eecbd0433686a5f947dfbe5b5412ae006ec6dd91
```

Run `python3 -IBS evaluation/upgrade.py --git-upgrade` from a checkout with full history.
The [upgrade exercise](../upgrade.py) checks a clean project and fast-forwards a disposable clone from [636c0d3](https://github.com/nazeeh111/Project-Z/tree/636c0d3d2488a4503b1fb4fd22ef1e138489ad9f) to your committed HEAD under a pending request. It compares the first response, settings, private files and research checkpoint, then registers each host. CI also tests replacing two earlier installations.
