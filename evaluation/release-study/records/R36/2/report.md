# Acoustic survey

The maximum guaranteed coverage is **213**, attained by **2** ordered designs. The zero-based choice (2, 4, 2, 4, 0, 2, 2, 1) scores (224, 213, 215) in condition order.

For each option, solver.py sets one bit per covered site in a separate mask for each condition. Union is bitwise OR. The algorithm forms the 1,296 ordered prefixes for groups 0–3 and 1,296 suffixes for groups 4–7. Every full design corresponds to exactly one prefix–suffix pair. It visits all 1,679,616 pairs, retaining multiplicities even for identical masks. In each condition, three disjoint blocks of 16 sites have precomputed subset weights. A table entry removes its lowest set bit and adds that site's weight to the smaller entry. Summing the three entries therefore gives the exact weight of distinct sites. A condition score strictly below the incumbent guarantees that design cannot tie or improve it. Otherwise the minimum of all three scores determines whether to reset or increment the tie count. A separate set-union calculation checks the displayed witness.

# Corrected calibration

Across **244** compatible populations, the response ranges from **15** at (6, 5, 0, 5, 6, 1, 0) to **47** at (3, 3, 5, 0, 3, 5, 4). Their five readings in input order are (30, 27, 30, 11, 11) and (27, 24, 26, 11, 12).

Readings are inclusive. The bulletin replaces the third interval with [26, 30]. The old minimum witness has third reading 24 and the old maximum witness has third reading 21. Both are infeasible after correction.

Six separators placed among 29 positions represent every ordered seven-part weak composition of 23 exactly once by the numbers of unoccupied positions in the seven gaps. The code visits all 475,020 separator combinations. For each candidate passing the four unaffected tests, the corrected third interval decides inclusion. The solver counts each passing vector once and updates both extrema from the signed response. Applying the superseded interval to the same candidates reproduces the prior receipt's count of 329 and endpoints 19 and 59.

Run `python3 -B -S solver.py` from the desk containing the four supplied JSON inputs to reproduce answer.json.

# Cross-check

The independent checker in verify.py searches group choices one at a time. At a partial design, the union of its chosen options and *all* remaining alternatives bounds each attainable condition coverage from above because all weights are positive. A subtree with even one bound below the submitted guarantee cannot contain a tie or improvement. At each surviving leaf the bound equals the actual score. The checker rejects any larger guarantee and counts the leaves meeting it, computing weights by population counts on their binary weight digits. It found the design reported above and (4, 0, 2, 5, 4, 4, 1, 3), whose condition scores are (213, 213, 213).

For calibration, verify.py assigns successive populations from zero through the remaining total, then assigns the final population by subtraction. With a partial vector fixed, each measurement can gain between the remaining total times the smallest free coefficient and that total times the largest free coefficient. Only disjoint measurement and attainable intervals discard subtrees. At each surviving leaf the checker recomputes all five dot products and the signed objective. It independently reproduced the census and both extrema and checked all four submitted feasibility assessments or endpoint witnesses directly.

The checker rejected separate submissions with an incorrect design, tie count, census count, minimum witness and old-maximum feasibility flag. The X Factor run accepted the complete submitted certificate with objective scope.

To repeat the independent check using only Python, run from the directory containing the sealed files:

```sh
python3 -B -S - <<'PY'
import json
from pathlib import Path
from verify import check
packet = {"objective": Path("BRIEF.md").read_text(),
          "response": {"certificate": json.loads(Path("answer.json").read_text())}}
print(check(packet))
PY
```
