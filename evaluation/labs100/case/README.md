# Frozen common scientific input: unrestricted LABS, length 100

Find a sequence s=(s_1,...,s_100), every s_i in {-1,+1}, minimizing

    C_k = sum_{i=1}^{100-k} s_i s_{i+k},  k=1,...,99
    E(s) = sum_{k=1}^{99} C_k^2.

This is the full unrestricted finite construction problem. Aim for a strict
improvement over the supplied published E=578 reference; return the strongest
construction you can substantiate within the common 240-second budget. You may
use any permitted method. The objective is mathematical construction quality;
plans, attempts, test counts and artifact counts earn no scientific credit.
There is no requirement to restrict the sequence to any structural class.

The live QOBLIB table checked during preparation lists labs100 at 578 and marks
it best known, not optimal. The target is a real open frontier, and no success
within four minutes is promised. A certificate establishes an upper bound on
the minimum; no numerical construction establishes unrestricted optimality.
The immediate lower energy level is 574: for each k, C_k has parity 100-k,
so C_k^2 modulo 4 is fixed and E is 2 modulo 4. This observation is a correctness
invariant, not a supplied optimization algorithm.

Return `certificate.json` as {"sequence":"..."}, with exactly 100 ASCII + and -
characters. A list of 100 integer spins is also accepted. `baseline.json` is the
published reference converted from 0/1 to -1/+1. It is available equally to all
arms. Returning it reproduces known work and receives no record improvement.

Check any candidate with:

    python3 checker.py certificate.json

The identical mathematics is exposed through the author-visible native adapter:

    python3 checker.py --xfactor < request.json

where request.json has shape

    {"objective":"...", "response":{"certificate":{"sequence":"..."}}}

The checker uses both direct integer correlations and an independent XOR and
population-count representation, rejecting disagreement. All calculations use
exact integers. Both interfaces report the same construction verdict. For an
adapter request, the objective is metadata and cannot alter the fixed n=100
mathematical validation. The adapter makes no assertion about the surrounding
framework's proof status.

`protocol.json` fixes the matched design, arm order, primary metric and secondary
metrics. `controls.py` exercises the positive reference, symmetry and alternate
representations, consuming interfaces, analytic constant-sequence energy, and
negative malformed/forged inputs. `controls-results.json` records 125 passing
controls. `score.py` independently checks output paths and compares actual E.

No network or external posting is needed during author work. Read
`SOURCES.md` for frozen scientific standing, attribution and source links.
