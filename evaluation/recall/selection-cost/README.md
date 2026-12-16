# Open one finding without hashing the entire project

Use `./research --recall RUN --find "sensor offset"` to locate a reading, then `./research --recall RUN --pick REF` to inspect it. The reader scans current local histories. When opening a reference it can first rule out entries whose saved contents could never produce that reference. A possible match must still pass the live file and premise checks. A change can make the reference unavailable. Open the listing again if that happens. There is no disk index to synchronize.

**All 400 paired replies were byte-identical on the revised implementation.** This includes opening every one of 80 shared references, pages, queries with corrections and direct word searches. Four other investigations had sharing disabled. Each project went through the same [change and failure controls](benchmark.py) before timing. These tested altered data, a missing file, a revised proof, a disputed interpretation, a withdrawn result and recovery. Separate [CLI tests](../../../tests/test_browse.py) also exercise paging and old references after a recheck.

### Final comparison

The 56 selections in each layout requested 162 findings. The baseline and the revision returned all 162. Each request rebuilt its state. Two rotations reversed the command order and which method ran first.

| Files per investigation | Receipt lookups | Evidence bytes hashed | CPU seconds | Elapsed seconds | Pairs with lower CPU |
|---|---:|---:|---:|---:|---:|
| Shared code, separate inputs | 4,480 → 162 | 17,723,216 → 1,482,550 | 2.629 → 0.620 | 40.45 → 8.52 | 56/56 |
| Shared code and data | 4,480 → 162 | 17,786,832 → 1,508,506 | 1.136 → 0.488 | 15.64 → 4.91 | 56/56 |

Median CPU savings were 35.6 and 11.3 ms per selection. The byte counts cover evidence files opened to recompute hashes. State files are still read, including for entries that cannot match. The trials charge CPU time for loading those histories and serializing outputs, excluding interpreter startup and the separately recorded setup. File sizes are logical bytes. Filesystem caching and contention affect timing.

### A change we dropped

The [first rotation](decision.md) screened both ranked searches and reference selections. All 400 paired responses matched. Ranked searches saved 9.6% and 9.2% of evidence bytes, short of the [15% requirement](protocol.md). The shared layout's combined control CPU rose 11.8%. We removed the extra ranking step before repeating the entire comparison.

In the second rotation the combined CPU for word searches and unranked listings rose 0.4% and 7.2%. The shared-file listing alone rose 17.1% on eight pairs. Ranked searches used identical file counts and bytes, with 1.7% and 3.3% **more** aggregate CPU. These data support a cheaper way to open a known result. They give no evidence of finding better answers or reducing model tokens. All the material was public before both tests.

### Replay

```sh
D=evaluation/recall/selection-cost
python3 -IBS "$D/report.py"
out="$(mktemp -d)"
python3 -IBS "$D/benchmark.py" "$out/repeat.jsonl"
python3 -IBS "$D/report.py" "$out/repeat.jsonl"
```

The first command checks the uncompressed digests and the two complete schedules. The others require a full Git checkout containing the [baseline](https://github.com/nazeeh111/X-Factor/tree/09be260a0e94e15a3fa0e7ebf541c155e180f6b1). They reconstruct both layouts from the [published cases](../interference/cases/README.md) and compare the original browser and the checked-out code within the same framework. Use [0512170](https://github.com/nazeeh111/X-Factor/tree/05121704df45e221332bc500ac9c540d64a541e6) for the first rotation and [1a69775](https://github.com/nazeeh111/X-Factor/tree/1a6977517d03b5a9e024be70fdf9becf4d505063) for the second. Run the reporting command from this revision.
