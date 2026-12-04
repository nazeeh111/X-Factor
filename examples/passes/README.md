# Learning and simplifying a checked chessboard proof

This native host run reproduced a classical result. Removing either pair of diagonally opposite corners from an 8 × 8 chessboard makes exact domino tiling impossible. The result and an Isabelle formalization predate this run. The fixed Lean theorem ranges over both diagonals and every list of adjacent dominoes. A permutation of the board cells demands exact coverage, with every square appearing once. [McCarthy’s parity proof](https://www-formal.stanford.edu/jmc/toughnut/toughnut.html) · [Paulson’s Isabelle formalization](https://www.cl.cam.ac.uk/~lp15/papers/Reports/mutil.pdf)

## Host learning responses

The host read the run’s learner packet after the checker accepted the proof. These are example responses at the three paces. A reader can pause at either prompt.

**Hint**

Look for a quantity that every legal domino placement leaves unchanged. Mark the squares by the parity of their row plus column and try placing a domino in each of its two orientations. Which marks does it cover?

**Guided check**

Use `+1` for an even square and `−1` for an odd square. Each domino adds zero to the total. Taking coordinates from 0 through 7, try adding the coordinates of both sets of opposite corners, `(0,0), (7,7)` and `(0,7), (7,0)`. For each pair, what total remains after the deletion?

**Worked answers**

A horizontal or vertical domino changes one coordinate by one, so its marks are opposite. In each row the eight entries alternate, giving four squares of each sign and a row sum of zero. The first pair of removed corners has coordinate sums 0 and 14, and subtracting their two `+1` marks leaves `−2`. The second pair has sums 7 and 7, and subtracting their two `−1` marks leaves `+2`. Any exact tiling would give total zero because each domino contributes zero. Lean checked this invariant both for the covered list and under permutations of that list.

## Host simplification

The baseline proof applies nonzero balance to an equality obtained by symmetry and transitivity. The replacement rewrites the zero-balance fact along the coverage equality in one step.

```lean
nonzero (Eq.trans (Eq.symm (perm_balance covers)) (tiled_balance ds))
nonzero (perm_balance covers ▸ tiled_balance ds)
```

Lean 4.19.0 checked both terms against the fixed `Chessboard.no_tiling` theorem with the same reported axiom dependencies (`Quot.sound`, `propext`). The verifier counted 15 tokens in the original final term and 8 in the replacement. This measure covers only the final expression, with the theorem, definitions, and supporting lemmas held fixed. The checker has a restricted term vocabulary and composes each submitted expression with the trusted theorem template.

A proof-producing model can also return `by exact` followed by one of these terms, with spaces or line breaks. The wrapper adds two tokens, bringing the shorter proof to 10. Submit the proof as the JSON `certificate` string. If Lean reports an argument type mismatch, the next research packet can show the actual and expected types. In this example, `tiled_balance ds` establishes zero balance for the dominoes’ cells. The corrected proof uses `perm_balance covers` to transfer that equality to the board.

## Reproduce

With Lean 4.19.0 installed locally, replay the native packet, baseline submission, learning packets and checks from the repository root.

```sh
python3 examples/passes/replay.py
```

The script creates an isolated temporary run with a fresh request ID. It checks a bad proof term, a valid term of the same length, a term outside the vocabulary, and evidence drift. It also asks Lean to check the modified theorem with one adjacent corner pair and verifies that the checked run’s state stayed byte-identical across both passes. The adjacent-corner case admits a tiling by running dominoes along the affected edge through its six remaining squares, then pairing the eight squares along each parallel row.
