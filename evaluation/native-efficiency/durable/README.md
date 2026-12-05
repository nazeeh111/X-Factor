# Interrupted encoder research

A new researcher took over each session from disk and received a previously withheld observation. Both strong direct research and the recorded X Factor method preserved the first checkpoint, independently checked it, updated the scientific result and replayed both versions from clean copies. Lost or unsupported attempts would have remained in the results. [Prospective protocol](PROTOCOL.md) · [Machine-readable results](results.json)

| Path | Initial verified handoff | Fresh researcher, updated handoff | Total active time |
|---|---:|---:|---:|
| Strong direct, with evidence record | 94.795 s | 78.772 s | 173.567 s |
| Recorded X Factor, revision `68ee118` | 109.432 s | 85.924 s | 195.356 s |

The new observation reduced 22 feasible encoder trajectories to three. The next experiment moved from tick 5 to tick 3. Both reports preserved the distinction between the two remaining acceleration modes and the three remaining trajectories. They identified the same three possible tick-9 marks. Each independently written checker rejected a corrupted saved result. The verified X Factor history connected both attempts within one run and retained evidence hashes for each. The direct workflow used linked on-disk research notes. [Direct handoff](records/direct/phase2/report.md) · [Direct audit trail](records/direct/research-record.md) · [Recorded handoff](records/recorded/phase2/report.md) · [Native checks](records/recorded/native-receipts.json)

Across this one transfer, the recorded method took 21.789 s longer. Outside the two scientific handoff folders, the direct researcher created one 2,235-byte evidence record. The recorded researcher created 15 files totaling 43,104 bytes, including the participant ledger, packets, configurations and native state. Input files, Git metadata, caches and markers are excluded. The extra files include requested evidence. The archive contains the scientific handoffs, both timers, direct notes, and the native history's verified claims and hashes. Native ledger references in the public archive point to the portable history extract.

The clock ran from dispatch of each fresh assistant to a clean external replay of its checkpoint. It stopped between sessions. Both arms received equal time limits and had one computational worker available. The sessions shared a host, with no scheduler, token or model CPU instrumentation. These two handoffs show recovery and validation under one changed observation. Their timing is descriptive.

Run `python3 evaluation/native-efficiency/durable/replay.py` from the repository root to reproduce both stages for both paths, challenge each checker, check the byte-preserved initial checkpoint and verify the native scientific evidence hashes.
