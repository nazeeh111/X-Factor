# Optical encoder evidence record

| Checkpoint | Evidence | Verified inference | Action |
|---|---|---|---|
| [First handoff](phase1/report.md) | [Original readings](phase1/observations.json), ticks 0 and 2 | [22 triples](phase1/feasible_triples.json), 18 target marks, all three acceleration modes. [Answer](phase1/answer.json) | Read tick 5, tied with tick 6 at a worst case of five triples. |
| [Second handoff](phase2/report.md) | [Same original readings](phase2/observations.json) and [tick-5 replicate](phase2/update.json), observed 1 ± 1 mark | [3 triples](phase2/feasible_triples.json), target marks 11, 21, 22, two constant-rate and one accelerating. [Answer](phase2/answer.json) | Read tick 3, tied with tick 6 at a worst case of two triples. |

## Verification trail

1. Compared the phase-1 observations with the project input. Ran the phase-1 solver and independent checker from copies in an empty temporary directory. Both regenerated JSON outputs matched the archived bytes, including the answer hash recorded below.
2. Copied both project inputs unchanged into phase2. The solver used direct modular quadratics. The checker used successive rate increments and intersections of feasible starting phases. The check covered all triples, each possible future reading, tie-breaking and the sorted forecast.
3. From a second empty temporary directory containing only the phase-2 inputs and scripts, ran `python3 -I solve.py` and `python3 -I check.py`. Both JSON outputs reproduced byte-for-byte. An external call to `python3 -I check.py bad.json` rejected an otherwise correct answer selecting tick 6 instead of tick 3. The saved answer retained its bytes.

| Artifact | SHA-256 |
|---|---|
| Original observations, both handoffs | dc86ba0579da0fcd87199e453002cc3b6355b92ccf4c5989232aa8cb1fb1a939 |
| Phase-1 answer | 42da938cf4c01547e3cfa9b8f90abed54a2acb0562f57c7c074675372e65be5c |
| Phase-1 triples | b71023eaf92e0ce8bceac01ac823c9633c7cce6acd8dce7d915dca6540743546 |
| Update | f649de5bc944f16a0c363de6010a468890a172d658a86b631745d1092aa06f14 |
| Phase-2 answer | 1d9246ccc7b571fe6664bba037a9b71b3e724c9923de11752baa66f9e3e1af81 |
| Phase-2 triples | 29701babc9364531c4536e0adb917fa5c763abec0ac91943dc638766c77f1d8c |
