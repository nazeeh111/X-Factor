# Why the mutilated chessboard cannot be tiled

![Opposite corners removed from an eight-by-eight chessboard leave thirty squares of one color and thirty-two of the other.](../../docs/media/chessboard.svg)

Start with all 64 unit cells of an 8 × 8 board. Removing diagonally opposite corners removes two cells of one color. The remaining totals are 30 and 32. Every horizontal or vertical domino covers exactly one cell of each color. Exact coverage would require equal totals.

[Board.lean](Board.lean) formalizes both diagonals. The statement quantifies over every finite domino list. A permutation of covered cells enforces coverage and multiplicity. Lean proves color balance for tiled lists and computes the imbalance on the actual boards.

With the pinned Lean 4.19.0 toolchain installed, run `lean Board.lean` in this directory. The expected axiom report is `[propext, Quot.sound]`. Replacing the deleted corner `(7,7)` with `(0,1)` gives an adjacent-corner board and the imbalance tactic fails. See the [companion proof experiment](../passes/README.md) for an executed adverse case.

This is a model-assisted Lean transcription of an established result. John McCarthy gave the parity argument, and Lawrence Paulson published an earlier Isabelle formalization. [McCarthy](https://www-formal.stanford.edu/jmc/toughnut/toughnut.html) · [Paulson](https://www.cl.cam.ac.uk/~lp15/papers/Reports/mutil.pdf)
