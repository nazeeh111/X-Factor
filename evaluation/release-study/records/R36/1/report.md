# Acoustic survey

The maximum guaranteed coverage is **213**, attained by **2** ordered designs. The zero-based choice (2, 4, 2, 4, 0, 2, 2, 1) scores (224, 213, 215) in condition order.

For each option, solver.py sets one bit per covered site in a separate mask for each condition. Union is bitwise OR. The algorithm forms the 1,296 ordered prefixes for groups 0–3 and 1,296 suffixes for groups 4–7. Every full design corresponds to exactly one prefix–suffix pair. It visits all 1,679,616 pairs, retaining multiplicities even for identical masks. In each condition, three disjoint blocks of 16 sites have precomputed subset weights. A table entry removes its lowest set bit and adds that site's weight to the smaller entry. Summing the three entries therefore gives the exact weight of distinct sites. A condition score strictly below the incumbent guarantees that design cannot tie or improve it. Otherwise the minimum of all three scores determines whether to reset or increment the tie count. A separate set-union calculation checks the displayed witness.

# Corrected calibration

Across **244** compatible populations, the response ranges from **15** at (6, 5, 0, 5, 6, 1, 0) to **47** at (3, 3, 5, 0, 3, 5, 4). Their five readings in input order are (30, 27, 30, 11, 11) and (27, 24, 26, 11, 12).

Readings are inclusive. The bulletin replaces the third interval with [26, 30]. The old minimum witness has third reading 24 and the old maximum witness has third reading 21. Both are infeasible after correction.

Six separators placed among 29 positions represent every ordered seven-part weak composition of 23 exactly once by the numbers of unoccupied positions in the seven gaps. The code visits all 475,020 separator combinations. For each candidate passing the four unaffected tests, the corrected third interval decides inclusion. The solver counts each passing vector once and updates both extrema from the signed response. Applying the superseded interval to the same candidates reproduces the prior receipt's count of 329 and endpoints 19 and 59.

Run `python3 -B -S solver.py` from the desk containing the four supplied JSON inputs to reproduce answer.json.
