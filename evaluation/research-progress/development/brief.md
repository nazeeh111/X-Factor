# Weighted toroidal packing

On a board with coordinates in `0, ..., modulus - 1`, each candidate `[id, r, c, weight]` uses one row, one column, and two affine diagonals. The two diagonal labels are `(r + c) mod modulus` and `(r + 2c) mod modulus`. A packing may use each label at most once within each of the four families. Labels in different families are separate resources.

Maximize the sum of candidate weights in a single feasible packing of this supplied instance. Improve the supplied incumbent if you can. Give a verified feasible weight and explain briefly how you found it. A tighter certified upper bound is separately valuable. If you find a structural observation, say what it explains and give a reproducible check. State the scope of the result and the remaining gap. Claim optimality only with a certificate for this instance.

- `instance.json` gives the modulus and complete candidate table. The weights are positive integers.
- `incumbent.json` is a feasible incumbent. `baseline-bound.json` is a valid upper bound certificate.
- Put your best packing in `witness.json` as `{"ids": [integer candidate IDs]}`. Check with `python3 verify.py witness.json` from this directory.
- An optional `bound.json` has a positive integer `denominator` and four `prices` rows of `modulus` nonnegative integer numerators in resource order row, column, first diagonal, second diagonal. The sum of the four prices used by each candidate must be at least its weight times the denominator. The floor of the total price divided by the denominator is an upper bound, since any feasible packing uses each resource at most once. Check with `python3 verify.py witness.json --bound bound.json`.
- Save a concise `result.md` and any source needed to reproduce an additional claim or rerun your search. The checker reports the raw objective on the supplied instance. Only a reproducible certificate can establish an upper bound.

The working time limit is five minutes. Use the assigned model and local computation. Work independently.
