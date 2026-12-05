# Runtime measurements

The adapter output control sends one valid reply and one 16 MiB invalid reply through the configured model interface seven times. With the frozen engine at `2d34193`, the temporary stdout file grew to 16,777,216 bytes before the engine retained its 1 MiB diagnostic. The revised reader counted the same 16,777,216 bytes, kept the same diagnostic and used zero temporary output files. Median wall times on the tested Mac were 20.45 and 20.47 ms for a valid reply, and 22.14 and 18.01 ms for the oversized reply, respectively. Timings include Python process startup. Run `python3 evaluation/performance/adapter_output.py --engine PATH` against either checkout. [Control](adapter_output.py) · [Duplex, early-close and timeout cases](../../tests/test_adapter_io.py)

The [checker replacement benchmark](recheck/README.md) measures how long it takes to replace the configuration, recheck a saved certificate and continue after a correction.

## Native launch and evidence reads

On this Mac, 15 alternating pairs against revision `3750aff` gave median native startup times of **169 ms before and 56 ms after**. Resuming an unchanged pending request took **112 ms before and 53 ms after**. The launcher now starts one Python process for either operation. The old launcher started three for a new investigation and two for resume. Each run received the same objective with learning off and no model or verifier. Both versions returned the same request content apart from the new run ID.

A separate control used 24 recorded attempts and supplementary claims referencing the same 32 MiB input. Reading status dropped from **nine hashes of the shared evidence to one**. Nine paired measurements gave medians of **172 ms before and 69 ms after**. Each new command still checks the current file contents. These timings measure framework overhead on a warmed filesystem. They do not estimate a change in scientific discovery or model inference time.

## Historical evidence retrieval

```sh
python3 evaluation/performance/retrieval.py --profile --iterations 13
```

The benchmark holds the engine and fixture corpus constant and swaps only the historical findings module. The baseline revision is `08be2d039523bd4097519575ed1657d1397cd4f0`. Each fresh-process sample invokes `xfactor.py next`, including Python startup, directory enumeration, JSON load, ranking, checkpoint write and stdout. The repeated-context samples call the same `xfactor.context` path and still enumerate files and load JSON. Both measurements use an ordinary warmed filesystem cache. They exclude fixture generation, model and verifier subprocesses. The runner compares each complete fresh request and the repeated historical findings before recording times.

| Sibling runs × attempts | State size | Fresh request baseline → updated | Repeated retrieval baseline → updated |
| --- | ---: | ---: | ---: |
| 24 × 10 | 0.20 MB | 49.707 → 48.995 ms | 2.785 → 2.397 ms |
| 240 × 24 | 4.82 MB | 109.780 → 100.734 ms | 58.325 → 48.631 ms |
| 240 × 24, with saved tool output | 11.07 MB | 115.238 → 104.976 ms | 66.546 → 56.796 ms |

The measurements use synthetic state files shaped like X Factor run records. The corpus includes current and historical memory opt-outs, a recheck, a corrupt peer file and a symlinked run. The ranking preserves the original matching terms, frequencies and tie ordering. It intersects each finding with the current query before taking the union with already-shared objective terms. This removes repeated stopword filtering and construction of full vocabulary sets. The profile shifts the remaining time toward tokenization and JSON decoding. [Raw measurements](retrieval-results.json)

The large runs took 8–9% less wall time to produce the full request. The small run is dominated by process startup, and the measured difference was about 0.7 ms. Model latency and production archive distributions were outside this benchmark. The [optional Rust exchange checker](native) has a separate scientific workload and timing protocol.

The [conditional freight history replay](../conditional-history/README.md) measures native request size and recovery after 101 checked attempts, an operator correction and two changes to registered data. It also compares the retained findings with a direct calculation from the complete source history.
