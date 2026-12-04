# Can a new investigator improve a known construction?

Three fresh investigators resumed the same order-23 Toeplitz determinant problem. Every investigator received a matrix with absolute determinant **2,501,739,991,269,376** and a verified exclusion around it. Each had six minutes to construct a better matrix. The comparison tested one addition to X Factor: an opening question asking whether the proposed search could reach a better result.

**All three retained the supplied determinant.** Their strongest checked alternatives also tied at **2,495,141,432,524,800**. Each was nine diagonal changes from the nearest listed orientation. Independent verification found that all three were row and column permutations of the same previously archived matrix.

| Workflow | Seed logged | Sealed |
| --- | ---: | ---: |
| Direct research | 230.0 s | 349.8 s |
| X Factor | 242.6 s | 338.2 s |
| X Factor + question | 229.8 s | 354.2 s |

Recording time is when the common checker first saved those bytes. An investigator could discover a candidate earlier. All final certificates were byte-identical to the supplied matrix. Every listed observation passed the blinded exact scorer. Separate modular and Newton-identity calculations agreed on all six ranked slot entries. [Exact scores](results.json) · [Time limits and file digests](manifest.json)

**Why the searches tied.** All three used circulant or periodic seeds and changes to Toeplitz diagonals. Their implementations differed. One used Fourier screening and tabu search, another used a Gram bound to screen defect patterns, and direct research enumerated neighborhoods around alternative seeds. No route raised the checked bound. Direct research also saved a weaker matrix with determinant magnitude **2,489,807,238,332,416**. Its distinct value proves inequivalence to all eight archived shell winners under signed row and column permutations. Priority beyond that catalog remains open. [Frozen submissions, search code and follow-up checks](snapshots.zip)

**What changed in X Factor.** We removed the automatic opening question under the preregistered decision rule. Ordinary guidance still asks whether an expensive search can reach a better result. The novelty review now prompts the investigator to check for equivalent constructions. In a separate native run, a fresh investigator recovered an explicit permutation from the raw matrices in two attempts. Its verifier accepted an equivalent certificate and rejected a damaged permutation and an incorrect determinant. This follow-up evaluated the finite catalog. The three timed investigators used the frozen kits.

## Two notions of distance

Let S be the archived matrix obtained by flipping diagonal −22 of the incumbent. For direct research and X Factor without the cue, the best outside matrix satisfies T[i,j] = S[(12−i) mod 23, (9−j) mod 23]. For X Factor with the cue the indices are [(13+i) mod 23, (10+j) mod 23]. The checker verifies every entry for each of the three permutations. These alternate encodings may serve as different starts in the diagonal search space. They belong to one matrix equivalence class. [Permutation certificates](relabelings.json)


Each matrix is defined by 45 diagonal signs. Changing at most seven signs from the supplied matrix, or from any of its eight listed symmetry orientations, can only make the determinant smaller. A better endpoint must lie outside these neighborhoods. A search may still travel through them. We also recorded the strongest explicitly checked witness outside the eight neighborhoods as a potential starting point for future work. A weaker alternative leaves the existing lower bound unchanged. [Local exclusion and exact shell maxima](../neighborhood/README.md)

## Repeat the experiment

The [protocol](protocol.json) set the primary outcome, secondary diagnostic and decision rule before dispatch. All three sessions used the same model and reasoning setting, one CPU worker, the same toolchain and public scientific inputs, in serial 360-second windows. Setup, reading, search and output completion all counted. Investigators worked from the dated source sheet without network access or human scientific intervention. Token use and precise hardware utilization were unmetered. The prior record was rebuilt from public evidence. The original investigations kept their memory opt-outs.

To repeat with fresh sessions, use a full Git checkout of this repository. Run this from the repository root.

```sh
python3 evaluation/search-decisions/continuation/prepare.py /tmp/xf-repeat
```

The destination must be new. The script exports the [frozen candidate](https://github.com/nazeeh111/X-Factor/commit/7a07e9c4acb6995159c75523b8e28d93c2623480), produces a second kit with the opening question and its skill reference removed, and creates identical desks with the witness, source sheet and regenerated research history. The study order was north without the cue, east with it and west direct. Start each clock immediately before giving the assignment to a fresh investigator.

```sh
cd /tmp/xf-repeat
python3 window.py workers/north sealed-north --seconds 360
```

Give every investigator the objective, prior, one worker, its own desk and the common science directory. Direct research may choose any local method and can read the same public studies bundled with the two kits. The two X Factor investigators receive only their assigned kit, its native skill, and its normal research command. Run scientific commands through `python3 budget.py run COMMAND` in each desk. Use `check.py FILE` for promising candidates, write the final `certificate.json` and seal with `python3 budget.py seal`. A valid file already on disk at cutoff also counts. Count missing or invalid submissions. The [common inputs and clock](inputs.zip) preserve the original study bytes.

To recheck just the historical result, run the following from the repository root.

```sh
python3 -B evaluation/search-decisions/continuation/replay.py
python3 -B evaluation/search-decisions/continuation/transfer.py --check
```

The transfer command starts a new native investigation and checks the contents of its first packet and the effect of a source opt-out. The scientific replay verifies the timing and certificates without model inference. A new experiment requires new model sessions.
